"""
Follow-up priority for the BP & blood sugar list (NCD program) of
SMART MASIPIT: which patients a BHW should visit first.

SMART MASIPIT sends numbers only, no names: for each patient of a sitio
the latest BP, FBS and RBS, days since the last check, the change in the
systolic BP over the last readings, age and the number of risk factors.
It also sends the barangay's history: for each past reading, the same
numbers then and whether the NEXT reading was high (BP 140/90 or more,
FBS 126 or more, or RBS 200 or more).

1. Rules (always): points from the usual cut-offs, e.g. BP 140/90 or more,
   FBS 126 / RBS 200 or more, no check for over 30 or 90 days, BP rising.
2. Model (when there is enough history): logistic regression on the
   history, checked by stratified cross-validation (ROC AUC) on readings
   it did not see. It is used only when it ranks the next readings better
   than the rules do; then the priority is 60% rules and 40% the model's
   chance that the next reading is high.

It is a guide for which visits to do first, not a diagnosis.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# Enough history before the model is tried.
MIN_PAIRS = 30
MIN_CLASS = 5
# The model must reach this AUC, and beat the rules, to be used.
MIN_AUC = 0.6
MODEL_WEIGHT = 0.4
# The model's chance is shown with the reasons whenever the model is used,
# since it moves every score (also a low chance, which lowers it).

LEVELS = ((50, "urgent"), (25, "high"), (10, "watch"), (0, "routine"))


@dataclass
class Features:
    systolic: int | None = None
    diastolic: int | None = None
    fbs: float | None = None
    rbs: float | None = None
    days_since: int | None = None
    systolic_change: int | None = None
    age: int | None = None
    risks: int = 0


def high_reading(f: Features) -> bool:
    """BP 140/90 or more, FBS 126 or more, or RBS 200 or more."""
    return (
        (f.systolic is not None and f.systolic >= 140)
        or (f.diastolic is not None and f.diastolic >= 90)
        or (f.fbs is not None and f.fbs >= 126)
        or (f.rbs is not None and f.rbs >= 200)
    )


def rules(f: Features) -> tuple[int, list[dict]]:
    """Points (0 to 100) and the reasons behind them, as codes with values."""
    score = 0
    reasons: list[dict] = []

    def add(points: int, code: str, value=None):
        nonlocal score
        score += points
        reasons.append({"code": code, "value": value, "points": points})

    if f.systolic is not None and f.diastolic is not None:
        bp = f"{f.systolic}/{f.diastolic}"
        if f.systolic >= 180 or f.diastolic >= 110:
            add(50, "bp_very_high", bp)
        elif f.systolic >= 160 or f.diastolic >= 100:
            add(35, "bp_stage2", bp)
        elif f.systolic >= 140 or f.diastolic >= 90:
            add(25, "bp_high", bp)
        elif f.systolic >= 130 or f.diastolic >= 85:
            add(10, "bp_elevated", bp)

    fbs, rbs = f.fbs, f.rbs
    if (fbs is not None and fbs >= 250) or (rbs is not None and rbs >= 300):
        add(40, "sugar_very_high", sugar_value(fbs, rbs, 250, 300))
    elif (fbs is not None and fbs >= 126) or (rbs is not None and rbs >= 200):
        add(25, "sugar_high", sugar_value(fbs, rbs, 126, 200))
    elif (fbs is not None and fbs >= 100) or (rbs is not None and rbs >= 140):
        add(10, "sugar_borderline", sugar_value(fbs, rbs, 100, 140))

    if f.days_since is None:
        add(30, "never_checked")
    elif f.days_since > 90:
        add(25, "overdue_90", f.days_since)
    elif f.days_since > 30:
        add(15, "overdue_30", f.days_since)

    if f.systolic_change is not None and f.systolic_change >= 10:
        add(10, "bp_rising", f.systolic_change)

    if f.age is not None and f.age >= 60:
        add(5, "age_60", f.age)

    if f.risks > 0:
        add(min(10, 3 * f.risks), "risk_factors", f.risks)

    return min(100, score), reasons


def sugar_value(fbs, rbs, fbs_cut, rbs_cut) -> str:
    """The reading that crossed the cut-off, FBS first."""
    if fbs is not None and fbs >= fbs_cut:
        return f"FBS {plain(fbs)}"
    return f"RBS {plain(rbs)}"


def plain(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:.1f}"


def level(score: int) -> str:
    return next(name for cut, name in LEVELS if score >= cut)


def matrix(rows: list[Features]) -> np.ndarray:
    """Model inputs; blanks are filled with usual values plus a flag."""
    out = []
    for f in rows:
        out.append([
            f.systolic if f.systolic is not None else 125,
            f.diastolic if f.diastolic is not None else 80,
            1.0 if f.systolic is None else 0.0,
            f.fbs if f.fbs is not None else 100,
            f.rbs if f.rbs is not None else 130,
            1.0 if f.fbs is None and f.rbs is None else 0.0,
            f.systolic_change if f.systolic_change is not None else 0,
            f.age if f.age is not None else 50,
            f.risks,
        ])
    return np.array(out, dtype=float)


def train(history: list[tuple[Features, bool]]):
    """
    The model and its check, or (None, check) when there is too little
    history or the model does not beat the rules.
    """
    pairs = len(history)
    labels = np.array([1 if high else 0 for _, high in history])
    minority = int(min(labels.sum(), pairs - labels.sum())) if pairs else 0
    check = {"pairs": pairs, "high_next": int(labels.sum()) if pairs else 0,
             "auc_model": None, "auc_rules": None, "folds": 0}

    if pairs < MIN_PAIRS or minority < MIN_CLASS:
        return None, check

    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score
    from sklearn.model_selection import StratifiedKFold, cross_val_predict
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    X = matrix([f for f, _ in history])
    folds = min(5, minority)
    model = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=1000))
    chance = cross_val_predict(
        model, X, labels,
        cv=StratifiedKFold(n_splits=folds, shuffle=True, random_state=7),
        method="predict_proba",
    )[:, 1]

    # Overdue days are not known for past readings, so the rules are
    # compared without them, as the model is.
    rule_scores = [rules(Features(**{**vars(f), "days_since": 0}))[0] for f, _ in history]

    check["auc_model"] = round(float(roc_auc_score(labels, chance)), 3)
    check["auc_rules"] = round(float(roc_auc_score(labels, rule_scores)), 3) if len(set(rule_scores)) > 1 else 0.5
    check["folds"] = folds

    if check["auc_model"] < MIN_AUC or check["auc_model"] <= check["auc_rules"]:
        return None, check

    return model.fit(X, labels), check


def prioritize(patients: list[tuple[str, Features]], history: list[tuple[Features, bool]]) -> dict:
    """Patients from first to visit to last, with the method that was used."""
    model, check = train(history)
    chances = model.predict_proba(matrix([f for _, f in patients]))[:, 1] if model is not None and patients else []

    out = []
    for i, (key, f) in enumerate(patients):
        score, reasons = rules(f)
        chance = None
        if model is not None:
            chance = round(float(chances[i]), 3)
            score = round((1 - MODEL_WEIGHT) * score + MODEL_WEIGHT * 100 * chance)
            reasons.append({"code": "model_high_next", "value": round(chance * 100), "points": None})
        out.append({"key": key, "score": int(score), "level": level(int(score)), "chance_high_next": chance, "reasons": reasons})

    out.sort(key=lambda row: (-row["score"], row["key"]))

    if model is not None:
        note = (f"Rules and a logistic regression model trained on {check['pairs']} past readings "
                f"(AUC {check['auc_model']} vs {check['auc_rules']} for the rules alone).")
    elif check["auc_model"] is not None:
        note = (f"Rules only: the model did not rank the next readings better than the rules "
                f"(AUC {check['auc_model']} vs {check['auc_rules']}).")
    else:
        note = (f"Rules only: not enough history yet ({check['pairs']} past readings, "
                f"{check['high_next']} followed by a high one; the model needs {MIN_PAIRS} and {MIN_CLASS}).")

    return {"method": "model" if model is not None else "rules", "check": check, "note": note, "patients": out}

"""
Checks of the follow-up priority (followup_priority.py) and
POST /followup-priority.

Run:  python test_followup_priority.py
"""

import os
import random

from followup_priority import MIN_PAIRS, Features, high_reading, level, prioritize, rules


def codes(f: Features) -> list[str]:
    return [r["code"] for r in rules(f)[1]]


def test_rules_use_the_usual_cut_offs():
    assert codes(Features(systolic=185, diastolic=95, days_since=3)) == ["bp_very_high"]
    assert codes(Features(systolic=150, diastolic=100, days_since=3)) == ["bp_stage2"]
    assert codes(Features(systolic=142, diastolic=80, days_since=3)) == ["bp_high"]
    assert codes(Features(systolic=120, diastolic=86, days_since=3)) == ["bp_elevated"]
    assert codes(Features(systolic=118, diastolic=76, days_since=3)) == []
    assert codes(Features(fbs=130, days_since=3)) == ["sugar_high"]
    assert codes(Features(rbs=320, days_since=3)) == ["sugar_very_high"]
    assert codes(Features(fbs=105, days_since=3)) == ["sugar_borderline"]
    assert rules(Features(fbs=130, days_since=3))[1][0]["value"] == "FBS 130"


def test_overdue_rising_age_and_risks():
    assert codes(Features(systolic=120, diastolic=80)) == ["never_checked"]
    assert codes(Features(systolic=120, diastolic=80, days_since=95)) == ["overdue_90"]
    assert codes(Features(systolic=120, diastolic=80, days_since=31)) == ["overdue_30"]
    assert codes(Features(systolic=128, diastolic=80, days_since=5, systolic_change=12)) == ["bp_rising"]
    score, reasons = rules(Features(systolic=120, diastolic=80, days_since=5, age=67, risks=4))
    assert [r["code"] for r in reasons] == ["age_60", "risk_factors"]
    assert score == 5 + 10  # risks capped at 10 points


def test_score_is_capped_and_levels():
    score, _ = rules(Features(systolic=200, diastolic=120, rbs=400, age=70, risks=3))
    assert score == 100
    assert level(100) == "urgent" and level(30) == "high" and level(12) == "watch" and level(0) == "routine"
    assert high_reading(Features(systolic=140)) and high_reading(Features(rbs=200)) and not high_reading(Features(systolic=139, diastolic=89))


def test_little_history_uses_the_rules_only():
    patients = [("aaaaaaaa", Features(systolic=170, diastolic=100, days_since=10)),
                ("bbbbbbbb", Features(systolic=118, diastolic=75, days_since=10))]
    out = prioritize(patients, [(Features(systolic=150, diastolic=95), True)] * 5)
    assert out["method"] == "rules"
    assert "not enough history" in out["note"]
    assert [p["key"] for p in out["patients"]] == ["aaaaaaaa", "bbbbbbbb"]
    assert out["patients"][0]["chance_high_next"] is None


def history(n: int, seed: int = 11) -> list:
    """Past readings where the next one is high mostly after a rising, high systolic and many risks."""
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        f = Features(
            systolic=rng.randint(105, 175), diastolic=rng.randint(65, 105),
            fbs=rng.choice([None, rng.randint(80, 200)]), rbs=None,
            systolic_change=rng.randint(-20, 25), age=rng.randint(35, 85), risks=rng.randint(0, 4),
        )
        pull = (f.systolic - 135) / 12 + f.systolic_change / 10 + f.risks / 2 - 1
        rows.append((f, rng.random() < 1 / (1 + pow(2.718, -pull))))
    return rows


def test_enough_history_trains_and_checks_the_model():
    out = prioritize([("cccccccc", Features(systolic=150, diastolic=92, days_since=12, systolic_change=15, risks=3))], history(300))
    check = out["check"]
    assert check["pairs"] == 300 and check["folds"] == 5
    assert 0 <= check["auc_model"] <= 1 and 0 <= check["auc_rules"] <= 1
    # This history follows a pattern the rules only partly see: the model wins.
    assert out["method"] == "model", out["note"]
    assert check["auc_model"] > check["auc_rules"]
    first = out["patients"][0]
    assert 0 <= first["chance_high_next"] <= 1
    assert "model_high_next" in [r["code"] for r in first["reasons"]]


def test_noise_does_not_get_the_model():
    rng = random.Random(5)
    noise = [(Features(systolic=rng.randint(110, 170), diastolic=rng.randint(70, 100)), rng.random() < 0.4) for _ in range(MIN_PAIRS * 3)]
    out = prioritize([("dddddddd", Features(systolic=120, diastolic=80, days_since=3))], noise)
    assert out["method"] == "rules"
    assert out["check"]["auc_model"] is not None


def test_api():
    os.environ.setdefault("CHATBOT_API_KEY", "k" * 40)
    from fastapi.testclient import TestClient
    import api

    key = {"X-API-Key": os.environ["CHATBOT_API_KEY"]}
    body = {"patients": [{"key": "abcdefgh12", "systolic": 165, "diastolic": 100, "days_since": 40, "risks": 1},
                         {"key": "zyxwvuts98", "systolic": 118, "diastolic": 76, "days_since": 5}],
            "history": [{"systolic": 150, "diastolic": 90, "high_next": True}]}
    with TestClient(api.app) as client:
        assert client.post("/followup-priority", json=body).status_code == 401
        ok = client.post("/followup-priority", json=body, headers=key)
        assert ok.status_code == 200, ok.text
        assert ok.json()["method"] == "rules"
        assert [p["key"] for p in ok.json()["patients"]] == ["abcdefgh12", "zyxwvuts98"]
        # 165/100 (35) + 40 days (15) + 1 risk factor (3) = 53
        assert ok.json()["patients"][0]["score"] == 53
        assert ok.json()["patients"][0]["level"] == "urgent"
        # No names: only the fields above are accepted.
        bad = {"patients": [{"key": "abcdefgh12", "systolic": 999}]}
        assert client.post("/followup-priority", json=bad, headers=key).status_code == 422
        named = {"patients": [{"key": "Juan Dela Cruz"}]}
        assert client.post("/followup-priority", json=named, headers=key).status_code == 422


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for test in tests:
        test()
        print("ok", test.__name__)
    print(f"{len(tests)} follow-up priority checks passed")

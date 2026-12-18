"""
Weekly forecast of document requests for SMART MASIPIT's Insights page.

SMART MASIPIT sends only counts per week for each document type (no names,
no personal details). For each series this module:

1. fits a Poisson regression (scikit-learn) on
   - the trend (week number),
   - the time of the year (two sine/cosine pairs: enrollment, holidays),
   - the recent level (mean of the previous 4 weeks);
2. checks it by time-series cross-validation: up to 4 times, it is trained
   without the 8 weeks that followed and forecasts them (backtest). The
   regularization (alpha) with the smallest error is kept, and compared
   with a plain average of the 8 weeks before each window;
3. forecasts the next weeks with the better of the two, with an 80% range
   (Poisson 10th to 90th percentile).

Too little history (fewer than MIN_WEEKS weeks or MIN_TOTAL requests)
gives the plain average, marked as such.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
from scipy.stats import poisson
from sklearn.linear_model import PoissonRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MIN_WEEKS = 12
MIN_TOTAL = 10
BACKTEST_WEEKS = 8
BACKTEST_WINDOWS = 4
ALPHAS = (0.5, 2.0, 5.0, 10.0)
RECENT = 4
MAX_HORIZON = 12
YEAR = 365.25 / 7  # weeks in a year


@dataclass
class Series:
    key: str
    starts: list[date]   # Mondays, one week apart
    counts: list[int]


def _season(start: date) -> list[float]:
    angle = 2 * math.pi * (start.timetuple().tm_yday / 7) / YEAR
    return [math.sin(angle), math.cos(angle), math.sin(2 * angle), math.cos(2 * angle)]


def _features(index: int, start: date, history: list[float]) -> list[float]:
    recent = history[-RECENT:] if history else [0.0]
    return [index / YEAR, *_season(start), math.log1p(sum(recent) / len(recent))]


def _fit(starts: list[date], counts: list[int], alpha: float):
    x = [_features(i, starts[i], counts[:i]) for i in range(len(counts))]
    model = make_pipeline(StandardScaler(), PoissonRegressor(alpha=alpha, max_iter=1000))
    model.fit(np.array(x), np.array(counts, dtype=float))
    return model


def _predict(model, starts: list[date], counts: list[int], horizon: int) -> list[float]:
    """Next `horizon` weeks; each prediction feeds the recent level of the next."""
    history = [float(c) for c in counts]
    out = []
    for step in range(horizon):
        index = len(history)
        start = starts[-1] + timedelta(weeks=step + 1)
        mean = float(model.predict(np.array([_features(index, start, history)]))[0])
        mean = max(mean, 0.0)
        out.append(mean)
        history.append(mean)
    return out


def _average(counts: list[int]) -> float:
    window = counts[-BACKTEST_WEEKS:] or [0]
    return sum(window) / len(window)


def _mae(predicted: list[float], actual: list[int]) -> float:
    return sum(abs(p - a) for p, a in zip(predicted, actual)) / len(actual)


def _range(mean: float) -> tuple[int, int]:
    if mean <= 0:
        return 0, 0
    return int(poisson.ppf(0.10, mean)), int(poisson.ppf(0.90, mean))


def forecast_series(series: Series, horizon: int) -> dict:
    counts, starts = series.counts, series.starts
    n, total = len(counts), sum(counts)
    future = [starts[-1] + timedelta(weeks=i + 1) for i in range(horizon)] if starts else []

    result = {"key": series.key, "weeks_of_history": n, "total": total}

    if n < MIN_WEEKS or total < MIN_TOTAL:
        mean = _average(counts)
        result.update(
            method="average",
            note=f"Kulang pa ang data (kailangan ng {MIN_WEEKS}+ linggo at {MIN_TOTAL}+ request). Simpleng average ng huling mga linggo.",
            backtest=None,
            forecast=[{"start": d.isoformat(), "mean": round(mean, 2), "low": _range(mean)[0], "high": _range(mean)[1]} for d in future],
        )
        return result

    backtest = None
    use_model = True
    alpha = ALPHAS[1]
    # Windows of 8 weeks at the end, each with at least MIN_WEEKS before it.
    origins = [n - BACKTEST_WEEKS * k for k in range(1, BACKTEST_WINDOWS + 1) if n - BACKTEST_WEEKS * k >= MIN_WEEKS]
    if origins:
        def error(candidate: float) -> float:
            total = 0.0
            for origin in origins:
                model = _fit(starts[:origin], counts[:origin], candidate)
                predicted = _predict(model, starts[:origin], counts[:origin], BACKTEST_WEEKS)
                total += _mae(predicted, counts[origin:origin + BACKTEST_WEEKS])
            return total / len(origins)

        scores = {candidate: error(candidate) for candidate in ALPHAS}
        alpha = min(scores, key=scores.get)
        model_mae = scores[alpha]
        baseline_mae = sum(
            _mae([_average(counts[:origin])] * BACKTEST_WEEKS, counts[origin:origin + BACKTEST_WEEKS]) for origin in origins
        ) / len(origins)
        use_model = model_mae <= baseline_mae
        backtest = {
            "weeks": BACKTEST_WEEKS,
            "windows": len(origins),
            "alpha": alpha,
            "mae_model": round(model_mae, 2),
            "mae_average": round(baseline_mae, 2),
            "model_better": use_model,
        }

    if use_model:
        model = _fit(starts, counts, alpha)
        means = _predict(model, starts, counts, horizon)
        method = "poisson_regression"
        note = (
            "Poisson regression (trend, panahon ng taon, at dami sa huling 4 na linggo)."
            + (f" Sa backtest ({backtest['windows']} × {BACKTEST_WEEKS} linggo), mas malapit ito sa totoo kaysa sa simpleng average." if backtest else " Wala pang sapat na linggo para sa backtest.")
        )
    else:
        means = [_average(counts)] * horizon
        method = "average"
        note = "Sa backtest, mas malapit ang simpleng average kaysa sa model, kaya iyon ang ginamit."

    result.update(
        method=method,
        note=note,
        backtest=backtest,
        forecast=[
            {"start": d.isoformat(), "mean": round(m, 2), "low": _range(m)[0], "high": _range(m)[1]}
            for d, m in zip(future, means)
        ],
    )
    return result


def forecast(series: list[Series], horizon: int) -> list[dict]:
    horizon = max(1, min(int(horizon), MAX_HORIZON))
    return [forecast_series(s, horizon) for s in series]

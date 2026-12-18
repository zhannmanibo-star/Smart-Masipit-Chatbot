"""
Checks of the document request forecast (forecast.py) and POST /forecast.

Run:  python test_forecast.py
"""

import math
import os
import random
from datetime import date, timedelta

from forecast import Series, forecast, MIN_WEEKS

MONDAY = date(2024, 12, 30)


def weeks(n: int, start: date = MONDAY) -> list[date]:
    return [start + timedelta(weeks=i) for i in range(n)]


def seasonal(n: int, seed: int = 7) -> list[int]:
    """About 6 a week, more around June (enrollment), with a slow rise."""
    rng = random.Random(seed)
    counts = []
    for i, d in enumerate(weeks(n)):
        june = math.exp(-((d.timetuple().tm_yday - 165) / 25) ** 2)
        mean = 6 + 0.03 * i + 10 * june
        # Poisson draw without numpy
        k, p, limit = 0, 1.0, math.exp(-mean)
        while True:
            p *= rng.random()
            if p <= limit:
                break
            k += 1
        counts.append(k)
    return counts


def test_too_little_history_gives_the_average():
    result = forecast([Series("barangay_clearance", weeks(5), [2, 0, 1, 3, 2])], 4)[0]
    assert result["method"] == "average", result
    assert "Kulang pa ang data" in result["note"]
    assert len(result["forecast"]) == 4
    assert result["forecast"][0]["start"] == (MONDAY + timedelta(weeks=5)).isoformat()
    assert result["forecast"][0]["mean"] == 1.6
    assert result["backtest"] is None


def test_seasonal_history_uses_the_model_and_sees_june():
    n = 78  # a year and a half: Dec 30, 2024 to about Jun 2026
    counts = seasonal(n)
    result = forecast([Series("barangay_clearance", weeks(n), counts)], 8)[0]
    assert result["method"] == "poisson_regression", result
    assert result["backtest"]["model_better"] is True
    assert result["backtest"]["mae_model"] <= result["backtest"]["mae_average"]
    assert result["backtest"]["windows"] == 4
    assert result["backtest"]["alpha"] in (0.5, 2.0, 5.0, 10.0)
    for week in result["forecast"]:
        assert 0 <= week["low"] <= week["mean"] <= week["high"] + 1, week
    # The forecast starts in late June 2026: still above the usual ~6 a week.
    assert result["forecast"][0]["mean"] > 7, result["forecast"][0]


def test_flat_noise_falls_back_to_the_average_when_it_is_better():
    rng = random.Random(3)
    counts = [rng.choice([0, 1, 1, 2]) for _ in range(40)]
    result = forecast([Series("certificate_of_closure", weeks(40), counts)], 4)[0]
    assert result["method"] in {"average", "poisson_regression"}
    assert result["backtest"] is not None
    if result["method"] == "average":
        assert result["backtest"]["model_better"] is False


def test_short_history_has_fewer_backtest_windows():
    n = 26  # MIN_WEEKS + 8 + 6: room for 1 window of 8 weeks
    result = forecast([Series("barangay_clearance", weeks(n), seasonal(n))], 4)[0]
    assert result["backtest"]["windows"] == 1, result["backtest"]


def test_horizon_is_capped():
    result = forecast([Series("x", weeks(MIN_WEEKS), [1] * MIN_WEEKS)], 99)[0]
    assert len(result["forecast"]) == 12


def test_api():
    os.environ.setdefault("CHATBOT_API_KEY", "k" * 40)
    from fastapi.testclient import TestClient
    import api

    with TestClient(api.app) as client:
        body = {"horizon": 3, "series": [{"key": "barangay_clearance", "weeks": [
            {"start": d.isoformat(), "count": c} for d, c in zip(weeks(30), seasonal(30))
        ]}]}
        assert client.post("/forecast", json=body).status_code == 401
        ok = client.post("/forecast", json=body, headers={"X-API-Key": os.environ["CHATBOT_API_KEY"]})
        assert ok.status_code == 200, ok.text
        assert ok.json()["series"][0]["key"] == "barangay_clearance"
        assert len(ok.json()["series"][0]["forecast"]) == 3

        gap = {"series": [{"key": "a", "weeks": [{"start": "2026-01-05", "count": 1}, {"start": "2026-01-19", "count": 1}]}]}
        assert client.post("/forecast", json=gap, headers={"X-API-Key": os.environ["CHATBOT_API_KEY"]}).status_code == 422
        bad_key = {"series": [{"key": "Bad Key!", "weeks": [{"start": "2026-01-05", "count": 1}]}]}
        assert client.post("/forecast", json=bad_key, headers={"X-API-Key": os.environ["CHATBOT_API_KEY"]}).status_code == 422


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for test in tests:
        test()
        print("ok", test.__name__)
    print(f"{len(tests)} forecast checks passed")

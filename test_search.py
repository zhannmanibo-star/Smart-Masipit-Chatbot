"""
Checks of the search of public posts (search.py) and POST /search, on
sample posts (search_posts.json) and questions (search_questions.csv,
search_holdout.csv):
questions whose answer is in a post must find it; questions with no post
about them (other topics, out of scope) must find nothing.

Run:  python test_search.py
Writes search_metrics.json.
"""

import csv
import json
import os
from pathlib import Path

from search import Post, search

BASE = Path(__file__).resolve().parent


def load():
    posts = [Post(**p) for p in json.loads((BASE / "search_posts.json").read_text(encoding="utf-8"))["posts"]]
    with (BASE / "search_questions.csv").open(encoding="utf-8-sig", newline="") as f:
        questions = list(csv.DictReader(f))
    return posts, questions


def evaluate(posts, questions):
    found_right = wrong = missed = refused = false_hits = 0
    errors = []
    for row in questions:
        hits = search(row["question"], posts, limit=1)
        top = hits[0]["id"] if hits else ""
        if row["expected"]:
            if top == row["expected"]:
                found_right += 1
            elif top:
                wrong += 1
                errors.append((row["question"], row["expected"], top))
            else:
                missed += 1
                errors.append((row["question"], row["expected"], "-"))
        elif top:
            false_hits += 1
            errors.append((row["question"], "-", top))
        else:
            refused += 1
    answerable = sum(1 for r in questions if r["expected"])
    return {
        "questions": len(questions),
        "answerable": answerable,
        "found_right": round(found_right / answerable, 3),
        "wrong_post": wrong,
        "missed": missed,
        "no_post_refused": round(refused / (len(questions) - answerable), 3),
        "false_hits": false_hits,
    }, errors


def test_sample_questions():
    """
    search_questions.csv was used to set MIN_SCORE, GENERIC and SYNONYMS;
    search_holdout.csv was written after that and never used to change
    anything, so it shows how search does on new questions.
    """
    posts, questions = load()
    with (BASE / "search_holdout.csv").open(encoding="utf-8-sig", newline="") as f:
        holdout = list(csv.DictReader(f))
    tuning, tuning_errors = evaluate(posts, questions)
    held, held_errors = evaluate(posts, holdout)
    (BASE / "search_metrics.json").write_text(
        json.dumps({"tuning_set": tuning, "holdout_set": held}, indent=2), encoding="utf-8"
    )
    print(json.dumps({"tuning_set": tuning, "holdout_set": held}, indent=2))
    for e in tuning_errors + held_errors:
        print("  ", e)
    assert tuning["found_right"] >= 0.9 and tuning["wrong_post"] <= 1 and tuning["false_hits"] <= 1, tuning
    assert held["found_right"] >= 0.75 and held["wrong_post"] <= 1 and held["false_hits"] <= 2, held


def test_snippet_is_the_best_sentence():
    posts, _ = load()
    hit = search("dalhin ba ang baby book sa bakuna", posts, limit=1)[0]
    assert hit["id"] == "ann:1"
    assert "baby book" in hit["snippet"], hit


def test_nothing_to_search():
    assert search("may bakuna ba", []) == []
    assert search("   ", [Post("a", "x", "y")]) == []
    assert search("po ba ang", [Post("a", "Po ba", "ang ng sa")]) == []


def test_api():
    os.environ.setdefault("CHATBOT_API_KEY", "k" * 40)
    from fastapi.testclient import TestClient
    import api

    posts, _ = load()
    body = {"question": "may libreng bakuna ba sa sabado", "posts": [p.__dict__ for p in posts]}
    with TestClient(api.app) as client:
        assert client.post("/search", json=body).status_code == 401
        ok = client.post("/search", json=body, headers={"X-API-Key": os.environ["CHATBOT_API_KEY"]})
        assert ok.status_code == 200, ok.text
        assert ok.json()["results"][0]["id"] == "ann:1"
        too_many = {"question": "x", "posts": [{"id": f"p{i}", "title": "t", "text": "x"} for i in range(301)]}
        assert client.post("/search", json=too_many, headers={"X-API-Key": os.environ["CHATBOT_API_KEY"]}).status_code == 422


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for test in tests:
        test()
        print("ok", test.__name__)
    print(f"{len(tests)} search checks passed")

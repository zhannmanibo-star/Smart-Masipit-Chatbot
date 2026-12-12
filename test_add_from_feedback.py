"""
Checks for add_from_feedback.py (no retraining; fast).

Run:  python test_add_from_feedback.py
"""

import json
from pathlib import Path

import add_from_feedback as feedback

BASE = Path(__file__).resolve().parent
FAILURES = []


def check(name: str, ok: bool) -> None:
    print(("  ok    " if ok else "  FAIL  ") + name)
    if not ok:
        FAILURES.append(name)


def main():
    intents = json.loads((BASE / "intents.json").read_text(encoding="utf-8-sig"))
    trained = intents["intents"][0]["patterns"][0]
    exam = next(iter(feedback.test_questions()[-5:]))

    keep, skipped = feedback.check([
        {"question": "may resibo bang ibibigay kapag cash ang inabot ko, tawagan ako sa 09171234567 o juan@example.com", "topic": "payment_info"},
        {"question": "ano ang paborito mong kulay ngayong pasko", "topic": "no_such_topic"},
        {"question": trained, "topic": intents["intents"][0]["tag"]},
        {"question": exam, "topic": "payment_info"},
        {"question": "  ", "topic": "payment_info"},
        {"question": "may resibo bang ibibigay kapag cash ang inabot ko, tawagan ako sa 09171234567 o juan@example.com", "topic": "payment_info"},
    ], intents)

    check("a new question is kept", len(keep) == 1 and keep[0][1] == "payment_info")
    check("numbers and emails are masked", keep and "[number]" in keep[0][0] and "[email]" in keep[0][0] and "0917" not in keep[0][0])
    check("unknown topic left out", any("unknown topic" in s for s in skipped))
    check("already trained left out", any("already in training" in s for s in skipped))
    check("test question left out", any("close to test question" in s for s in skipped))
    check("empty left out", any("too short" in s for s in skipped))
    check("the same question twice is added once", len(keep) == 1)

    before = {"real right": .87, "real wrong": 1, "staff right": .84, "staff wrong": 0,
              "exam right": .92, "exam wrong": 1, "conversation": True}
    check("same or better is kept", feedback.problems(before, {**before, "exam right": .93}) == [])
    check("one more wrong answer is not kept", feedback.problems(before, {**before, "staff wrong": 1}) != [])
    check("a lower exam is not kept", feedback.problems(before, {**before, "exam right": .91}) != [])
    check("failed conversation checks are not kept", feedback.problems(before, {**before, "conversation": False}) != [])
    check("staff right may move a little", feedback.problems(before, {**before, "staff right": .83}) == [])

    print()
    print("All checks passed." if not FAILURES else f"{len(FAILURES)} check(s) failed.")
    raise SystemExit(1 if FAILURES else 0)


if __name__ == "__main__":
    main()

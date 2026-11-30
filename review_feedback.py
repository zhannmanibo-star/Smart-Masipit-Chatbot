"""
Review list from the assistant feedback that residents and staff left.

1. In SMART MASIPIT, open Assistant feedback and press Download CSV
   (choose "Unanswered" or "Not helpful", or leave it on all).
2. Run:
       python review_feedback.py assistant-feedback.csv
3. Open the new feedback_review_<date>.csv. For each question, fill in:
       correct_topic  the intent tag that should answer it (see topics list
                      printed at the end), or "out_of_scope"
       use_as         "test" (add to real_questions.csv first) or
                      "training" (add as an example in intents.json) or "skip"
   A person decides every row. This script never changes intents.json,
   the test files or the model.

Only 👎 (down) and unanswered questions are listed; 👍 answers are counted
in the summary. The same question asked many times is listed once, with
how many times it was asked. "model_guess_now" is what the current model
answers today, so questions fixed by later training are easy to spot.
"""

import csv
import json
import sys
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

from chatbot_engine import ChatbotEngine, normalize_text

BASE = Path(__file__).resolve().parent

OUTPUT_COLUMNS = [
    "question", "rating", "times_asked", "last_date", "language",
    "topic_shown", "model_guess_now", "confidence_now", "suggestions_now",
    "already_in", "correct_topic", "use_as", "note",
]


def clean(value: str) -> str:
    """Remove the ' that the download adds before text starting with = + - @."""
    value = (value or "").strip()
    return value[1:] if value.startswith("'") else value


def safe_cell(value) -> str:
    """Stops spreadsheet programs from running text that starts like a formula."""
    value = str(value)
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def known_questions() -> dict[str, str]:
    """Questions already in training or in the test files."""
    found = {}
    data = json.loads((BASE / "intents.json").read_text(encoding="utf-8-sig"))
    for intent in data["intents"]:
        for pattern in intent["patterns"]:
            found.setdefault(normalize_text(pattern), "training")
    for name, label in (("real_questions.csv", "real test"), ("staff_questions.csv", "staff test")):
        path = BASE / name
        if path.exists():
            with path.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    found.setdefault(normalize_text(row.get("question", "")), label)
    return found


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python review_feedback.py assistant-feedback.csv")

    source = Path(sys.argv[1])
    with source.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    needed = {"date", "rating", "question", "answer_topic", "language"}
    if not rows or not needed.issubset(rows[0].keys()):
        raise SystemExit(f"{source} is not the Assistant feedback download (columns: {', '.join(sorted(needed))}).")

    counts = {"up": 0, "down": 0, "unanswered": 0}
    grouped: "OrderedDict[str, dict]" = OrderedDict()
    for row in rows:
        rating = clean(row["rating"]).lower()
        counts[rating] = counts.get(rating, 0) + 1
        if rating not in ("down", "unanswered"):
            continue
        question = clean(row["question"])
        key = normalize_text(question)
        if not key:
            continue
        item = grouped.get(key)
        if item is None:
            # The download is newest first, so the first row is the latest.
            grouped[key] = {
                "question": question,
                "ratings": {rating},
                "times_asked": 1,
                "last_date": clean(row["date"]),
                "language": clean(row["language"]),
                "topic_shown": clean(row["answer_topic"]),
            }
        else:
            item["ratings"].add(rating)
            item["times_asked"] += 1

    engine = ChatbotEngine()
    known = known_questions()
    output_rows = []
    for key, item in grouped.items():
        result = engine.get_response(item["question"])
        output_rows.append({
            "question": item["question"],
            "rating": " + ".join(sorted(item["ratings"])),
            "times_asked": item["times_asked"],
            "last_date": item["last_date"],
            "language": item["language"],
            "topic_shown": item["topic_shown"],
            "model_guess_now": result.intent,
            "confidence_now": "" if result.confidence is None else f"{result.confidence:.2f}",
            "suggestions_now": ", ".join(result.suggestions),
            "already_in": known.get(key, ""),
            "correct_topic": "",
            "use_as": "",
            "note": "",
        })

    # Most asked first, so the biggest gaps are reviewed first.
    output_rows.sort(key=lambda r: -r["times_asked"])

    target = BASE / f"feedback_review_{datetime.now():%Y%m%d}.csv"
    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows({k: safe_cell(v) for k, v in row.items()} for row in output_rows)

    print(f"Feedback rows: {len(rows)}  (👍 {counts.get('up', 0)}, 👎 {counts.get('down', 0)}, "
          f"unanswered {counts.get('unanswered', 0)})")
    print(f"Questions to review: {len(output_rows)}  → {target.name}")
    already = sum(1 for r in output_rows if r["already_in"])
    if already:
        print(f"  {already} are already in training or a test file (column already_in).")
    print("\nTopics for correct_topic:")
    print("  " + ", ".join(sorted(engine.responses.keys())))
    print("\nReminder: put new test questions in real_questions.csv before adding training examples,"
          " and never train on a test question.")


if __name__ == "__main__":
    main()

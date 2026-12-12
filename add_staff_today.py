"""
SMART MASIPIT assistant, December 13, 2026: "Ano ang gagawin ko ngayon?"

A new topic, staff_today, for staff asking what is waiting for them
("ano ang gagawin ko ngayon", "what's pending for me"). SMART MASIPIT
answers it with its own list of waiting work for that person's role (new
requests, accounts to verify, residents' questions, fees to collect,
follow-ups), each with a link; the answer below is for a resident who asks
it, and points them to their own requests.

Adds the topic with its examples, Filipino and English answers and a
suggestion label. Every example is checked first against intents.json and
every test question (real, staff, follow-up, exam).

Backups are written first. Run, then retrain:
    python add_staff_today.py
    python train.py
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
NEW_TOPIC = "staff_today"

ANSWER_FIL = (
    "Para sa barangay staff ang listahan ng mga gawain na naghihintay.\n"
    "\n"
    "• Ang mga request mo at ang kalagayan nila ay nasa My Document Requests.\n"
    "• Ang mga abiso para sa iyo ay nasa bell sa itaas."
)
ANSWER_EN = (
    "The list of waiting work is for barangay staff.\n"
    "\n"
    "• Your requests and where they are now are in My Document Requests.\n"
    "• Notices for you are under the bell at the top."
)
LABEL = ("Ano ang gagawin ko ngayon?", "What should I do today?")

EXAMPLES = [
    "ano ang mga gagawin ko ngayong araw",
    "ano ang mga dapat kong asikasuhin ngayong araw",
    "anong naghihintay sa akin",
    "may naghihintay ba sa akin na trabaho",
    "ano ang mga pending ko",
    "listahan ng gawain ko ngayon",
    "ano ang uunahin ko ngayong araw",
    "may kailangan ba akong tapusin ngayon",
    "buod ng trabaho ko ngayon",
    "ano ang mga nakabinbin na kailangan kong gawin",
    "pakita mo ang mga naghihintay sa akin",
    "ano na ang kailangan kong aksyunan",
    "may bago ba akong dapat gawin",
    "ano ang to do ko ngayon",
    "anong trabaho ang naiwan pa",
    "ilan lahat ang naghihintay sa akin",
    "what should i do today",
    "what is waiting for me",
    "what's pending for me",
    "show me my tasks for today",
    "anything i need to work on",
    "my to do list",
    "what needs my attention",
    "summary of my work today",
    "do i have anything pending",
]


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def too_close(example: str, question: str) -> bool:
    a, b = set(key(example).split()), set(key(question).split())
    return bool(a | b) and len(a & b) / len(a | b) >= 0.5


def py_string(text: str, indent: str = "        ") -> str:
    parts = re.split(r"(?<=\n)", text)
    close = indent[:-4]
    return "(\n" + "\n".join(indent + json.dumps(p, ensure_ascii=False) for p in parts if p) + "\n" + close + ")"


def read(path: Path) -> tuple[str, bool]:
    source = path.read_bytes().decode("utf-8")
    return source.replace("\r\n", "\n"), "\r\n" in source


def write(path: Path, source: str, crlf: bool) -> None:
    path.write_bytes((source.replace("\n", "\r\n") if crlf else source).encode("utf-8"))


def test_questions() -> list[str]:
    found = []
    for name, columns in (
        ("real_questions.csv", ("question",)),
        ("staff_questions.csv", ("question",)),
        ("followup_questions.csv", ("question", "previous")),
        ("exam_questions.csv", ("question",)),
    ):
        with (BASE / name).open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                found += [row[c] for c in columns if row.get(c)]
    return found


def main():
    intents_path = BASE / "intents.json"
    data = json.loads(intents_path.read_text(encoding="utf-8-sig"))
    if any(intent["tag"] == NEW_TOPIC for intent in data["intents"]):
        raise SystemExit(f"{NEW_TOPIC} is already there; nothing changed.")

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"]}
    tests = test_questions()
    problems = []
    for pattern in EXAMPLES:
        if key(pattern) in existing:
            problems.append(f"already in training: {pattern}")
        for question in tests:
            if too_close(pattern, question):
                problems.append(f"too close to test question \"{question}\": {pattern}")
        existing.add(key(pattern))
    if problems:
        raise SystemExit("Nothing changed:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for name in ("intents.json", "english_responses.py", "suggestion_labels.py"):
        source = BASE / name
        (BASE / f"{source.stem}.before-staff-today-{stamp}{source.suffix}").write_bytes(source.read_bytes())

    # 1. intents.json: the topic, its Filipino answer and examples.
    data["intents"].append({"tag": NEW_TOPIC, "patterns": EXAMPLES, "responses": [ANSWER_FIL]})
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    # 2. English answer.
    english_path = BASE / "english_responses.py"
    source, crlf = read(english_path)
    anchor = '\n    "document_pickup_representative": ('
    if source.count(anchor) != 1:
        raise SystemExit("English anchor not found once.")
    source = source.replace(anchor, '\n    "' + NEW_TOPIC + '": ' + py_string(ANSWER_EN) + ",\n" + anchor)
    write(english_path, source, crlf)

    # 3. Suggestion label.
    labels_path = BASE / "suggestion_labels.py"
    source, crlf = read(labels_path)
    anchor = '    "document_cancel": ('
    if source.count(anchor) != 1:
        raise SystemExit("Label anchor not found once.")
    source = source.replace(
        anchor,
        '    "' + NEW_TOPIC + '": (' + json.dumps(LABEL[0], ensure_ascii=False) + ", " + json.dumps(LABEL[1]) + "),\n" + anchor,
    )
    write(labels_path, source, crlf)

    print(f"New topic {NEW_TOPIC} with {len(EXAMPLES)} examples. Backups: *.before-staff-today-{stamp}.*")


if __name__ == "__main__":
    main()

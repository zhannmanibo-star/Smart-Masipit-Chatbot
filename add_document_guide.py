"""
SMART MASIPIT assistant, December 13, 2026: "which document do I need?"

Residents often do not know which certificate to request; they say what it
is for ("para sa trabaho", "for the hospital"). These questions go to
document_list, and SMART MASIPIT then offers a short guide (a question or
two) that ends with the right document and a request button.

Every example is checked first: it must not already be in intents.json and
must not be close to any test question (real_questions.csv,
staff_questions.csv, followup_questions.csv, exam_questions.csv).

Backup is written first. Run, then retrain:
    python add_document_guide.py
    python train.py
"""

import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

EXAMPLES = {
    "document_list": [
        "hindi ko alam kung aling certificate ang kukunin ko",
        "di ko sure kung anong papeles ang dapat i-request",
        "tulungan mo akong pumili ng dokumento",
        "pa help pumili ng tamang certificate",
        "anong papel ang kailangan ko para mag apply ng trabaho",
        "para sa scholarship anong certificate ang kukunin",
        "anong dokumento ang hinihingi ng ospital",
        "para sa libing ng tatay ko anong papel ang kailangan",
        "anong certificate ang kailangan sa pag loan sa bangko",
        "anong barangay document ang kailangan para sa nbi",
        "magsasara na ang tindahan ko anong papel ang kukunin",
        "anong papeles ang dapat ipakita para patunayan na dito ako nakatira",
        "which certificate should i request",
        "i am not sure which document i need",
        "applying for work, which paper should i get",
        "which barangay paper is for the hospital",
        "help me choose the right certificate",
        "what should i request for my scholarship",
        "anong klase ng certificate ang bagay sa akin",
        "saan sa mga dokumento ang para sa pag-eenroll",
    ],
}


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def too_close(example: str, question: str) -> bool:
    a, b = set(key(example).split()), set(key(question).split())
    return bool(a | b) and len(a & b) / len(a | b) >= 0.5


def test_questions() -> list[str]:
    found = []
    for name, columns in (
        ("real_questions.csv", ("question",)),
        ("staff_questions.csv", ("question",)),
        ("followup_questions.csv", ("question", "previous")),
        ("exam_questions.csv", ("question",)),
    ):
        path = BASE / name
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                found += [row[c] for c in columns if row.get(c)]
    return found


def main():
    intents_path = BASE / "intents.json"
    raw = intents_path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    first = EXAMPLES["document_list"][0]
    if any(key(p) == key(first) for p in by_tag["document_list"]["patterns"]):
        raise SystemExit("This update is already there; nothing changed.")

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"]}
    tests = test_questions()
    problems = []
    for tag, patterns in EXAMPLES.items():
        if tag not in by_tag:
            problems.append(f"unknown topic: {tag}")
        for pattern in patterns:
            if key(pattern) in existing:
                problems.append(f"already in training: {pattern}")
            for question in tests:
                if too_close(pattern, question):
                    problems.append(f"too close to test question \"{question}\": {pattern}")
            existing.add(key(pattern))
    if problems:
        raise SystemExit("Nothing changed:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    (BASE / f"intents.before-document-guide-{stamp}.json").write_bytes(raw)

    for tag, patterns in EXAMPLES.items():
        by_tag[tag]["patterns"] += patterns

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    print(f"Added {sum(map(len, EXAMPLES.values()))} examples to {len(EXAMPLES)} topics.")
    print(f"Backup: intents.before-document-guide-{stamp}.json")


if __name__ == "__main__":
    main()

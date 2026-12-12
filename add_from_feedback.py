"""
SMART MASIPIT assistant: teach it from real questions it missed.

In SMART MASIPIT, Administration → Assistant Feedback, an admin picks the
right topic for a question the assistant did not answer (🤔) or answered
badly (👎), then presses "Download para sa chatbot". That gives
new_examples.json. Put the file here and run:

    python add_from_feedback.py new_examples.json

What it does:
1. Checks every question: the topic must exist, the question must not be in
   the training already, and it must not be close to a test question
   (real_questions.csv, staff_questions.csv, followup_questions.csv,
   exam_questions.csv) so the tests stay honest. Emails and long numbers
   are masked. Questions that fail are listed and left out.
2. Runs every test on the current model (before).
3. Backs up the files it changes, adds the questions, retrains, and runs
   every test again (after).
4. Keeps the new model only if no test got more wrong answers, the exam and
   the real questions did not go down, and the conversation checks pass.
   Otherwise it puts every file back as it was and says why.

If it was kept: commit and push, and Render deploys it.
"""

import csv
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

# Files train.py and the tests write: restored if the new model is not kept.
OUTPUTS = [
    "intents.json", "intent_model.joblib", "responses.json", "training_metrics.json",
    "cv_predictions.csv", "cv_errors.csv", "confusion_matrix.png",
    "real_questions_metrics.json", "real_questions_results.csv",
    "staff_questions_metrics.json", "staff_questions_results.csv",
    "exam_metrics.json", "exam_results.csv",
]

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LONG_NUMBER = re.compile(r"\d[\d\s-]{5,}\d")


def mask(text: str) -> str:
    return LONG_NUMBER.sub("[number]", EMAIL.sub("[email]", text))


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
        if path.exists():
            with path.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    found += [row[c] for c in columns if row.get(c)]
    return found


def check(examples: list[dict], intents: dict) -> tuple[list[tuple[str, str]], list[str]]:
    """The (question, topic) pairs to add, and why the others were left out."""
    tags = {intent["tag"] for intent in intents["intents"]}
    existing = {key(p) for intent in intents["intents"] for p in intent["patterns"]}
    tests = test_questions()
    keep, skipped = [], []

    for item in examples:
        question = mask(" ".join(str(item.get("question", "")).split()))[:300]
        topic = str(item.get("topic", ""))
        if not question or len(key(question)) < 3:
            skipped.append(f"empty or too short: {question!r}")
        elif topic not in tags:
            skipped.append(f"unknown topic {topic!r}: {question}")
        elif key(question) in existing:
            skipped.append(f"already in training: {question}")
        elif any(too_close(question, test) for test in tests):
            close = next(test for test in tests if too_close(question, test))
            skipped.append(f"close to test question \"{close}\": {question}")
        else:
            keep.append((question, topic))
            existing.add(key(question))

    return keep, skipped


def run(*args: str) -> int:
    return subprocess.run([sys.executable, *args], cwd=BASE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def results() -> dict:
    """Run every test; read the numbers they save."""
    conversation_ok = run("test_conversation.py") == 0
    for script in ("test_real_questions.py", "test_staff_questions.py", "test_exam.py"):
        run(script)
    read = lambda name: json.loads((BASE / name).read_text(encoding="utf-8"))
    real, staff, exam = read("real_questions_metrics.json"), read("staff_questions_metrics.json"), read("exam_metrics.json")
    return {
        "real right": real["answered_right"], "real wrong": real["wrong_answers"],
        "staff right": staff["answered_right"], "staff wrong": staff["wrong_answers"],
        "exam right": exam["answered_right"], "exam wrong": exam["wrong_answers"],
        "conversation": conversation_ok,
    }


def problems(before: dict, after: dict) -> list[str]:
    found = []
    for name in ("real wrong", "staff wrong", "exam wrong"):
        if after[name] > before[name]:
            found.append(f"{name}: {before[name]} → {after[name]}")
    for name in ("real right", "exam right"):
        if after[name] < before[name] - 1e-9:
            found.append(f"{name}: {before[name]:.1%} → {after[name]:.1%}")
    if not after["conversation"]:
        found.append("conversation checks failed")
    return found


def show(before: dict, after: dict) -> None:
    print(f"\n{'':16}{'before':>10}{'after':>10}")
    for name in before:
        fmt = (lambda v: "pass" if v else "FAIL") if name == "conversation" else \
              (lambda v: f"{v:.1%}") if "right" in name else str
        print(f"{name:16}{fmt(before[name]):>10}{fmt(after[name]):>10}")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().split("\n\n")[1])
        print("\nUsage: python add_from_feedback.py new_examples.json")
        return 2

    source = Path(argv[1])
    try:
        data = json.loads(source.read_text(encoding="utf-8-sig"))
        examples = data["examples"] if isinstance(data, dict) else data
        assert isinstance(examples, list)
    except (OSError, ValueError, KeyError, AssertionError):
        print(f"Cannot read {source}: expected the file from \"Download para sa chatbot\".")
        return 2

    intents_path = BASE / "intents.json"
    intents = json.loads(intents_path.read_text(encoding="utf-8-sig"))
    keep, skipped = check(examples, intents)

    for reason in skipped:
        print("Left out —", reason)
    if not keep:
        print("Nothing to add.")
        return 1

    print(f"Checking the current model ({len(keep)} question(s) to add)…")
    before = results()

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f".before-feedback-{stamp}"
    backup.mkdir()
    for name in OUTPUTS:
        if (BASE / name).exists():
            shutil.copy2(BASE / name, backup / name)

    by_tag = {intent["tag"]: intent for intent in intents["intents"]}
    for question, topic in keep:
        by_tag[topic]["patterns"].append(question)
    text = json.dumps(intents, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    print("Retraining…")
    trained = run("train.py") == 0
    after = results() if trained else {**before, "conversation": False}
    show(before, after)

    found = problems(before, after) if trained else ["train.py failed"]
    if found:
        for name in OUTPUTS:
            if (backup / name).exists():
                shutil.copy2(backup / name, BASE / name)
        shutil.rmtree(backup)
        print("\nNOT KEPT — everything was put back as it was:")
        for problem in found:
            print("  •", problem)
        print("Check the topics chosen for these questions, or add more varied examples.")
        return 1

    shutil.copy2(backup / "intents.json", BASE / f"intents.before-feedback-{stamp}.json")
    shutil.rmtree(backup)
    print(f"\nKEPT — {len(keep)} question(s) added. Backup: intents.before-feedback-{stamp}.json")
    for question, topic in keep:
        print(f"  {topic}: {question}")
    print("Commit and push to deploy it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

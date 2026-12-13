"""
SMART MASIPIT assistant, December 13, 2026: the Ayuda tracker was removed.

SMART MASIPIT no longer records ayuda (relief) per household, so the
assistant drops its topic aid_programs:
- intents.json: the topic, its examples and answer; "ayuda" taken out of
  the "what can you do" answer (Filipino);
- english_responses.py, staff_responses.py, suggestion_labels.py: its
  English, staff and label entries, and "ayuda" in the English "what can
  you do" answer;
- test questions: questions about ayuda in the real and exam tests are now
  out_of_scope (the assistant should not answer them); the staff and
  follow-up ones are removed.

Backups are written first. Run, then retrain:
    python remove_aid_programs.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
TOPIC = "aid_programs"

CAPABILITIES_FIL = (
    ("health modules, ayuda, events,", "health modules, events,"),
    ("makikita ang status ng sarili mong document request at ang naitalang ayuda ng inyong household.",
     "makikita ang status ng sarili mong document request."),
)
CAPABILITIES_EN = (
    ("health modules, ayuda, events,", "health modules, events,"),
    ("you see the status of your own document requests and the ayuda recorded for your household.",
     "you see the status of your own document requests."),
)

FILES = (
    "intents.json", "english_responses.py", "staff_responses.py", "suggestion_labels.py",
    "real_questions.csv", "exam_questions.csv", "staff_questions.csv", "followup_questions.csv",
)


def read(path):
    raw = path.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    return raw.replace("\r\n", "\n"), crlf


def write(path, text, crlf):
    path.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))


def replace_once(text, old, new, where):
    if text.count(old) != 1:
        raise SystemExit(f"{where}: expected once: {old[:60]!r}")
    return text.replace(old, new)


def cut_block(text, start, end, where):
    """Remove from the line starting with `start` up to (not including) `end`."""
    if text.count(start) != 1:
        raise SystemExit(f"{where}: start not found once: {start!r}")
    a = text.index(start)
    b = text.index(end, a)
    return text[:a] + text[b:]


def main():
    data = json.loads((BASE / "intents.json").read_text(encoding="utf-8-sig"))
    if not any(intent["tag"] == TOPIC for intent in data["intents"]):
        raise SystemExit(f"{TOPIC} is not there; nothing changed.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for name in FILES:
        source = BASE / name
        (BASE / f"{source.stem}.before-remove-aid-{stamp}{source.suffix}").write_bytes(source.read_bytes())

    # 1. intents.json
    data["intents"] = [intent for intent in data["intents"] if intent["tag"] != TOPIC]
    for intent in data["intents"]:
        if intent["tag"] == "chatbot_capabilities":
            text = intent["responses"][0]
            for old, new in CAPABILITIES_FIL:
                text = replace_once(text, old, new, "intents.json capabilities")
            intent["responses"][0] = text
    out = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    (BASE / "intents.json").write_bytes(out.encode("utf-8"))

    # 2. English answers
    path = BASE / "english_responses.py"
    text, crlf = read(path)
    text = cut_block(text, '    "aid_programs": (\n', '    "ask_barangay_staff": (', "english_responses.py")
    for old, new in CAPABILITIES_EN:
        text = replace_once(text, old, new, "english_responses.py capabilities")
    write(path, text, crlf)

    # 3. Staff answers and the staff page area
    path = BASE / "staff_responses.py"
    text, crlf = read(path)
    a = text.index('    "aid_programs": {\n')
    b = text.index("\n    },\n", a) + len("\n    },\n")
    text = text[:a] + text[b:]
    text = replace_once(text, '    "aid_programs": "households",\n', "", "staff_responses.py areas")
    write(path, text, crlf)

    # 4. Suggestion label
    path = BASE / "suggestion_labels.py"
    text, crlf = read(path)
    text = replace_once(text, '    "aid_programs": ("May ayuda ba?", "Is there any aid?"),\n', "", "suggestion_labels.py")
    write(path, text, crlf)

    # 5. Test questions
    for name, keep in (("real_questions.csv", True), ("exam_questions.csv", True),
                       ("staff_questions.csv", False), ("followup_questions.csv", False)):
        path = BASE / name
        text, crlf = read(path)
        lines = text.split("\n")
        changed = 0
        out_lines = []
        for line in lines:
            if line.endswith(",aid_programs"):
                changed += 1
                if keep:
                    out_lines.append(line[: -len("aid_programs")] + "out_of_scope")
                continue
            out_lines.append(line)
        write(path, "\n".join(out_lines), crlf)
        print(f"{name}: {changed} question(s) {'now out_of_scope' if keep else 'removed'}")

    print(f"Removed {TOPIC}. Backups: *.before-remove-aid-{stamp}.*")


if __name__ == "__main__":
    main()

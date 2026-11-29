"""
"Sino ang secretary?" and "sino ang treasurer?" now go to the barangay
officials topic. SMART MASIPIT shows the names of the Punong Barangay, the
Barangay Secretary, the Barangay Treasurer and the Kagawad below the answer.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_officials_names.py
    python train.py
The English answer is in english_responses.py.
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

TAG = "barangay_officials"

RESPONSE = (
    "Ang mga opisyal ng Barangay Masipit ay ang Punong Barangay (Kapitan), ang mga "
    "Kagawad (Sangguniang Barangay Members), ang Barangay Secretary, at ang Barangay "
    "Treasurer. Ang pangalan ng Punong Barangay ang nakalagay sa mga dokumentong "
    "inilalabas ng barangay, at isang Kagawad ang saksi sa Oath of Undertaking. "
    "Makikita sa ibaba ang kasalukuyang nakatala sa SMART MASIPIT, kung mayroon."
)

PATTERNS = [
    "sino ang secretary ng barangay",
    "sino ang barangay secretary",
    "sino ang kalihim ng barangay",
    "ano pangalan ng secretary",
    "sino ang sekretarya ng masipit",
    "sino ang treasurer ng barangay",
    "sino ang barangay treasurer",
    "sino ang ingat-yaman ng barangay",
    "ano pangalan ng treasurer",
    "sino ang tesorero",
    "who is the barangay secretary",
    "who is the secretary of masipit",
    "who is the barangay treasurer",
    "name of the barangay treasurer",
    "sino secretary nyo",
    "sino treasurer nyo",
]


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    if TAG not in by_tag:
        raise SystemExit(f"{TAG} is missing; run add_assistant_topics.py first.")

    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    if any(p.casefold() in seen for p in PATTERNS[:1]):
        raise SystemExit("This script was already applied.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-officials-names-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    for pattern in PATTERNS:
        key = pattern.casefold().strip()
        if key in seen:
            raise SystemExit(f"Example already used by another topic: {pattern}")
        seen.add(key)
        by_tag[TAG]["patterns"].append(pattern)

    by_tag[TAG]["responses"] = [RESPONSE]

    # Same format as the original file: 2-space indent, UTF-8, CRLF line endings.
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    print(f"Backup: {backup.name}")
    print(f"Added {len(PATTERNS)} examples to {TAG}")
    print("Next: python train.py")


if __name__ == "__main__":
    main()

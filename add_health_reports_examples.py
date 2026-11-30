"""
Examples for health staff work and the Reports page (November 30, 2026):
registering a patient (health_patient_record), recording and correcting a
consultation (health_consultation_history), who opened a patient record
(health_privacy_access), and counts of released documents, residents and
the report download (census_summary).

Health staff and officials who can open Reports get their own answers from
staff_responses.py ("health" and "reports" areas).

The examples are new sentences, not the test questions, so the test results
stay honest.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_health_reports_examples.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

EXAMPLES = {
    "health_patient_record": [
        "paano mag-register ng pasyente sa health records",
        "saan ang register patient button",
        "paano maglagay ng bagong pasyente sa health center records",
        "how do i add a new patient record",
        "paano hanapin ang residente bago gawing patient",
        "bagong pasyente na wala pang record sa barangay",
        "add patient sa health module",
    ],
    "health_consultation_history": [
        "saan ilalagay ang check-up ng pasyente",
        "paano mag save ng konsulta",
        "paano mag-encode ng consultation sa system",
        "nagkamali ako sa na-save na consultation",
        "paano maglagay ng clarification sa consultation",
        "how do i fix a wrong consultation entry",
        "how to record a patient consultation",
        "pwede bang burahin ang maling consultation",
    ],
    "health_privacy_access": [
        "sino ang nag-open ng patient record",
        "saan ang access history ng health records",
        "may log ba kung sino tumingin sa record ng pasyente",
        "who viewed this patient's record",
        "activity history ng pasyente",
    ],
    "census_summary": [
        "ilang dokumento ang na-release ngayong taon",
        "bilang ng na-issue na clearance kada buwan",
        "report ng certificates na nailabas",
        "paano i-export ang report",
        "download ng barangay report sa csv",
        "how many documents were released this month",
        "saan ang reports page",
        "taunang report ng barangay",
        "bilang ng registered residents ngayon",
        "how many people are in the resident registry",
    ],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    duplicates = [p for patterns in EXAMPLES.values() for p in patterns if p.casefold().strip() in seen]
    if duplicates:
        raise SystemExit(f"Already used (or already applied): {duplicates}")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-health-reports-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    added = 0
    for tag, patterns in EXAMPLES.items():
        if tag not in by_tag:
            raise SystemExit(f"Unknown topic: {tag}")
        for pattern in patterns:
            by_tag[tag]["patterns"].append(pattern)
            added += 1

    # Same format as the original file: 2-space indent, UTF-8, CRLF line endings.
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    print(f"Backup: {backup.name}")
    print(f"Added {added} examples")
    print("Next: python train.py")


if __name__ == "__main__":
    main()

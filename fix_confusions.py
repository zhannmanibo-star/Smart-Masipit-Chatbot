"""
Topics the model mixed up (from confusion_report.py, November 30, 2026).

1. Labels fixed:
   - "barangay business clearance" questions move from out_of_scope to
     service_not_offered. The business permit questions moved there on
     November 30 already, and the service_not_offered answer names business
     clearance. Mayor's permit stays out of scope (it is the municipality's).
   - "ikaw ba ay robot" moves from out_of_scope to chatbot_capabilities, like
     "tao ba ang kausap ko".
2. Examples that show the difference between topics that were mixed up.

Test questions for these pairs were added to real_questions.csv and
staff_questions.csv before these examples were written. This script
refuses an example that is already in the training data or in a test
file (ignoring capital letters and punctuation).

A backup of intents.json is written first. Run, then retrain:
    python fix_confusions.py
    python train.py
"""

import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

MOVES = {
    ("out_of_scope", "service_not_offered"): [
        "Paano kumuha ng Barangay Business Clearance?",
        "Paano magapply ng business clearance para sa tindahan?",
        "Barangay business clearance requirements para sa negosyo",
        "How do I obtain a business clearance for my shop?",
    ],
    ("out_of_scope", "chatbot_capabilities"): [
        "ikaw ba ay robot",
    ],
}

EXAMPLES = {
    # Who can see or opened health records (not adding or finding a patient).
    "health_privacy_access": [
        "may nakakita na ba ng consultation ko",
        "may record ba kung sino ang nagbukas ng patient file",
        "who opened this patient's health record",
        "makikita ba ng ibang residente ang consultation ko",
        "ligtas ba ang health data ko sa system",
        "protected ba ang medical information ko",
        "access log ng health records",
        "sino lang ang may access sa clinical records",
    ],
    # Adding, finding or editing a patient.
    "health_patient_record": [
        "paano i-enroll ang bagong patient sa health module",
        "paano gumawa ng patient record para sa walk-in",
        "sino ang naglalagay ng health record sa system",
        "add new patient in the health module",
        "paano hanapin ang record ng pasyente",
        "paano i-edit ang patient profile",
    ],
    # How the system protects personal data in general.
    "data_privacy": [
        "paano pinoprotektahan ng system ang personal information",
        "is my personal information safe in smart masipit",
        "ano ang ginagawa ng system sa personal data ko",
        "sino sa barangay ang nakakakita ng personal details ko",
    ],
    # The user's own rights: download, copy, close the account.
    "privacy_my_data": [
        "ano ang mga karapatan ko bilang data subject",
        "rights ko sa ilalim ng data privacy act",
        "pwede ko bang i-download ang personal data ko",
        "request a copy of my personal information",
        "kopya ng personal information ko na nasa barangay",
        "data subject rights",
    ],
    # Prices and payments that are not barangay documents.
    "out_of_scope": [
        "magkano ang singil sa tubig",
        "magkano ang kuryente kada kilowatt",
        "magkano ang tuition sa kolehiyo",
        "magkano ang presyo ng gasolina ngayon",
        "magkano ang bayad sa nbi clearance",
        "magkano ang upa ng bahay dito",
        "magkano ang lisensya sa lto",
        "saan nagbabayad ng buwis sa lupa",
        "real property tax payment",
        "ano ang hobby mo",
        "kantahan mo ako",
        "gawan mo ako ng tula",
        "can you book my flight",
        "can you renew my driver's license",
        "may x-ray ba sa barangay",
        "saan ang botika na bukas ngayon",
        "schedule ng pagkuha ng basura",
    ],
    # Fees of barangay documents.
    "payment_info": [
        "magkano ang certificate of residency",
        "magkano ang certificate of indigency",
        "libre ba ang indigency",
    ],
    # Choosing the day and time.
    "document_pickup_time": [
        "mag-iskedyul ng pagkuha ng certificate",
        "anong araw pwede ko itakda ang pagkuha",
        "saan ilalagay ang petsa na kukunin ko ang dokumento",
        "i-reschedule ang pagkuha ng certificate",
        "change the date of my pickup",
    ],
    # Picking up: what to bring, where, when it is ready.
    "document_pickup": [
        "kailangan ba ng id sa pagkuha ng dokumento",
        "ready for release na, saan kukunin",
        "paano kunin ang certificate pag handa na",
    ],
    "chatbot_capabilities": [
        "chatbot ka ba",
        "are you human or a bot",
        "pwede bang dito ko i-upload ang id ko",
        "pwede ko bang ipadala sa chat ang valid id",
        "send ko na lang dito ang picture ng id ko",
    ],
    # Staff moving a request along (not the resident picking it up).
    "document_request_process": [
        "anong button para ma-ready for release ang certificate",
        "how to move an approved request to ready for release",
    ],
    "document_cancel": [
        "i-withdraw ang request ko",
        "i no longer need my certificate request",
        "mali ang na-request ko paano ito tanggalin",
        "hindi na itutuloy ang request",
        "pwede bang ipa-cancel sa staff ang request ko",
        "kanselahin na lang ang request",
    ],
    # Everyday ways of asking how a request is going.
    "document_status": [
        "kumusta na ang application ko",
        "ano na balita sa clearance ko",
        "may update na ba sa certificate ko",
    ],
    "census_household_update": [
        "paano idagdag ang bagong silang sa household",
        "add newborn to household",
        "isama ang bagong miyembro ng pamilya sa household record",
    ],
    "admin_tools": [
        "paano i-reset ng admin ang two-factor ng staff",
        "reset two-factor for another user",
        "disable two-factor of a staff member",
    ],
    "system_overview": [
        "ano pa ang ibang features ng system",
        "what features does smart masipit have",
        "ano ang laman ng portal bukod sa request ng dokumento",
    ],
}


def key(text: str) -> str:
    """Same question regardless of capital letters and punctuation."""
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def test_questions() -> set[str]:
    found = set()
    for name in ("real_questions.csv", "staff_questions.csv", "followup_questions.csv"):
        path = BASE / name
        if not path.exists():
            continue
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                for column in ("question", "previous"):
                    if row.get(column):
                        found.add(key(row[column]))
    return found


def main():
    data = json.loads(INTENTS.read_text(encoding="utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    for (source, target), patterns in MOVES.items():
        wanted = {key(p) for p in patterns}
        found = [p for p in by_tag[source]["patterns"] if key(p) in wanted]
        if len(found) != len(patterns):
            raise SystemExit(f"Examples to move from {source} were not found.")
        by_tag[source]["patterns"] = [p for p in by_tag[source]["patterns"] if key(p) not in wanted]
        by_tag[target]["patterns"].extend(found)

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"]}
    tests = test_questions()
    problems = []
    for tag, patterns in EXAMPLES.items():
        if tag not in by_tag:
            problems.append(f"unknown topic {tag}")
        for pattern in patterns:
            k = key(pattern)
            if k in existing:
                problems.append(f"already in training: {pattern}")
            if k in tests:
                problems.append(f"is a test question: {pattern}")
            existing.add(k)
    if problems:
        raise SystemExit("Nothing changed:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    (BASE / f"intents.before-confusions-{stamp}.json").write_bytes(INTENTS.read_bytes())

    for tag, patterns in EXAMPLES.items():
        by_tag[tag]["patterns"].extend(patterns)

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    moved = sum(len(p) for p in MOVES.values())
    added = sum(len(p) for p in EXAMPLES.values())
    print(f"Moved {moved} examples, added {added}. Backup: intents.before-confusions-{stamp}.json")


if __name__ == "__main__":
    main()

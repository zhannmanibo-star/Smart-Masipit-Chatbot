"""
More examples for topics the tests show are weak (November 29, 2026):
pickup vs. status, choosing a pickup time, ayuda "this week", events,
requests for a child, the minimum age, the resident registry, a plain English "how do I
request", and staff steps (reject, mark ready, QR that will not scan, new
sign-ups, posting a notice).

The examples are new sentences, not the test questions, so the test
results stay honest.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python strengthen_weak_topics.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

EXAMPLES = {
    "document_pickup": [
        "ready na ang request ko paano kukunin",
        "nakalagay ready for release ano ang susunod",
        "ano gagawin pag ready for release na ang dokumento",
        "approved na ang request pero wala pang ready",
        "bakit approved pa lang at hindi pa pwedeng kunin",
        "my request says ready for release what now",
        "what does approved but not ready yet mean",
        "ready na daw ang clearance ko saan kukunin",
    ],
    "document_pickup_time": [
        "saan ako pipili ng oras para kunin ang papel",
        "paano pumili kung kailan kukunin ang dokumento",
        "saan ilalagay ang petsa ng pickup",
        "where can i set the day i will get my document",
        "pano mamili ng araw ng kuha",
    ],
    "aid_programs": [
        "may ayuda ba ngayong buwan",
        "may relief goods ba ngayon",
        "may bigayan ba ng bigas sa barangay",
        "is there any relief this month",
        "will there be ayuda next week",
        "may tulong ba galing barangay ngayon",
        # Staff
        "nagkamali ako ng household sa ayuda paano itama",
        "paano burahin ang maling entry sa ayuda tracker",
        "undo ng ayuda na naitala sa maling pamilya",
        "how do i remove a wrong ayuda entry",
    ],
    "barangay_events": [
        "anong mga event ng barangay ngayong buwan",
        "may palaro ba sa barangay ngayong buwan",
        "may clean-up drive ba sa barangay",
        "may pulong ba ang mga residente sa barangay",
        "when is the next barangay activity",
    ],
    "document_for_dependent": [
        "pwede ba ako humingi ng certificate para sa anak ko",
        "certificate ng menor de edad gamit ang account ko",
        "can i request a document for my daughter",
        "my child is 12 can i request a clearance for him",
    ],
    "census_registration": [
        "ano ang pagkakaiba ng resident record at online account",
        "kailangan ko ba ng account para mapasama sa registry",
        "is the resident record the same as my login",
    ],
    "census_requirements": [
        "ano ang mga kailangan para mapasama sa listahan ng residente",
        "requirements para maging rehistradong residente",
        "what do i need to be added to the resident registry",
    ],
    "document_request_process": [
        "how can i get a certificate online",
        "how do i apply for a barangay document",
        "how to request documents here",
        # Staff
        "paano tanggihan ang document request",
        "paano mag decline ng request ng residente",
        "how do i reject a document request",
        "paano palitan ang status para handa nang kunin",
        "paano ilipat sa ready for release",
        "how do i mark a request as ready",
    ],
    "document_qr_code": [
        "ayaw mabasa ng scanner ang qr",
        "hindi ma-scan ang qr code ng residente",
        "the qr code will not scan",
    ],
    "account_pending": [
        "saan makikita ang mga bagong nag-sign up",
        "listahan ng mga bagong account na naghihintay",
        "where are the new sign ups",
    ],
    "account_minimum_age": [
        "elementary pa lang ako pwede na ba mag register",
        "high school pa lang ako pwede ba gumawa ng account",
        "bata pa ako pwede ba ako mag-account",
        "i am still in grade school can i sign up",
    ],
    "document_walk_in": [
        "may tao sa opisina na gustong humingi ng dokumento",
        "walk in na residente gusto mag request paano",
        "may nakapila sa hall na hihingi ng clearance",
        "a resident is here at the office and wants a document",
    ],
    "barangay_announcements": [
        "paano mag post ng anunsyo",
        "paano gumawa ng announcement para sa residente",
        "how do i make an announcement",
    ],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    first = next(iter(EXAMPLES.values()))[0]
    if first.casefold() in seen:
        raise SystemExit("This script was already applied.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-weak-topics-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    added = 0
    for tag, patterns in EXAMPLES.items():
        if tag not in by_tag:
            raise SystemExit(f"Unknown topic: {tag}")
        for pattern in patterns:
            key = pattern.casefold().strip()
            if key in seen:
                raise SystemExit(f"Example already used: {pattern}")
            seen.add(key)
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

"""
More staff examples (November 29, 2026), so staff questions about their own
pages are answered directly more often: scanning a QR that will not read,
finding new requests, rejecting and marking a request ready, recording a
release, today's pickups, walk-in requests (also for residents without an
account), new sign-ups to verify, posting
announcements and events, fixing a cashbook entry, and adding a Kagawad.

The examples are new sentences, not the test questions, so the test results
stay honest.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python strengthen_staff_topics.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

EXAMPLES = {
    "document_qr_code": [
        "ayaw basahin ng camera ang qr code",
        "malabo ang qr sa phone ng residente hindi ma scan",
        "camera not reading the qr code",
        "pano kung hindi gumagana ang scanner ng qr",
    ],
    "document_status": [
        "saan ko makikita ang mga bagong request",
        "listahan ng mga naipasang request",
        "where are the new document requests",
        "saan nakalista ang mga submitted na request",
    ],
    "document_request_process": [
        "paano hindi aprubahan ang request ng residente",
        "saan pipindutin para tanggihan ang request",
        "how do i decline a request with a reason",
        "paano ilagay na handa na ang dokumento para kunin",
        "paano gawing ready ang request matapos i-print",
        "how do i set a request to ready for release",
    ],
    "document_pickup": [
        "paano itala na nakuha na ng residente ang papel",
        "saan ilalagay kung sino ang kumuha ng dokumento",
        "how do i record that the document was released",
        "sino-sino ang kukuha ng dokumento ngayong araw",
        "listahan ng pickup para sa araw na ito",
        "where are today's pickups",
    ],
    "document_walk_in": [
        "may residenteng nandito sa opisina gusto ng clearance",
        "paano i-encode ang request ng taong nasa harap ko",
        "resident at the counter wants to request a document",
        # Residents without an account
        "pwede ba humingi ng dokumento kahit walang online account",
        "wala akong cellphone pwede pa rin ba mag request sa barangay",
        "can i get a certificate at the office without an account",
    ],
    "account_pending": [
        "saan makikita ang mga bagong nagparehistro",
        "listahan ng mga nag-sign up na hindi pa approved",
        "where do i see people who just registered",
        "sino ang mga bagong account na i-ve-verify",
    ],
    "barangay_announcements": [
        "paano maglagay ng anunsyo para makita ng residente",
        "paano mag publish ng paalala sa website",
        "how do i publish a notice on the website",
        "gumawa ng bagong anunsyo para sa landing page",
    ],
    "barangay_events": [
        "paano maglagay ng bagong event sa calendar",
        "paano mag schedule ng aktibidad ng barangay",
        "how do i add an event to the calendar",
    ],
    "treasury": [
        "mali ang halagang na-encode ko sa cashbook",
        "paano itama ang entry na mali ang amount",
        "how do i fix a wrong amount in the cashbook",
    ],
    "barangay_officials": [
        "paano maglagay ng bagong kagawad",
        "saan idadagdag ang pangalan ng kagawad",
        "how do i add a new kagawad name",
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
    backup = BASE / f"intents.before-staff-topics-{stamp}.json"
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

"""
Examples that separate topics that are easy to mix up (November 29, 2026):
"approved" vs. "ready for release" (document_pickup), choosing the pickup
day and time (document_pickup_time), what the resident registry needs
(census_requirements), and staff marking a request ready
(document_request_process).

The examples are new sentences, not the test questions, so the test results
stay honest.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python clarify_similar_topics.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

EXAMPLES = {
    "document_pickup": [
        "ano ibig sabihin kapag approved na pero hindi pa pwede kunin",
        "approved na ang status pero wala pang abiso na ready",
        "pagkakaiba ng approved at ready for release",
        "what is the difference between approved and ready for release",
        "approved na ba ibig sabihin pwede ko na kunin",
        "ready for release na ang clearance ko ano na",
        "nakalagay ready for release sa request ko ano gagawin",
    ],
    "document_pickup_time": [
        "saan ko ilalagay ang araw na kukunin ko",
        "saan ilalagay ang oras ng pagkuha ng clearance",
        "paano itakda kung kailan ko kukunin ang certificate",
        "where do i put the time i will pick it up",
        "saan pipiliin ang schedule ng pagkuha",
        "saan ko isusulat kung kailan ako kukuha ng papel",
        "saan nakalagay ang pagpili ng petsa ng pagkuha",
    ],
    "census_requirements": [
        "ano ang mga kailangan para ma-rehistro sa records ng barangay",
        "anong impormasyon ang kailangan para mapasama sa resident registry",
        "requirements to be registered in the resident registry",
        "ano ang kailangang ibigay para ma-register bilang residente",
    ],
    "document_request_process": [
        # Staff
        "paano markahan na handa na ang request",
        "paano i-mark ang request bilang handa nang kunin",
        "i-mark as ready ang request ng residente",
        "how do i mark a document ready for pickup",
        "paano i-reject ang request ng residente",
        "paano i-mark na rejected ang request",
    ],
    "notifications": [
        "paano malaman sa phone kapag handa na ang request",
        "may abiso ba sa cellphone kapag ready na ang dokumento",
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
    backup = BASE / f"intents.before-similar-topics-{stamp}.json"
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

"""
Maternal Health Record, page 2 (December 1, 2026).

SMART MASIPIT now records, inside each maternal record: supplements given
(Td, FeSO4, CaCO3, iodine, deworming), laboratory and imaging tests,
the delivery (once) and postpartum visits, and prints the full two-page
form with the midwife's and nurse's signatures.

1. The health_maternal answers are written again (resident answer in
   intents.json and english_responses.py; staff answer in
   staff_responses.py) to include these.
2. Examples are added so questions about delivery, postpartum visits,
   supplements and laboratory results reach health_maternal, plus a few
   health_no_advice examples about pregnancy medicine and results, and
   immunization examples about a child's vaccine (so "bakuna" stays there).
3. Signing out: the three log-out examples in account_access move to
   account_profile_settings, where the other five are, and the Filipino
   account_profile_settings answer says how to sign out (the English one
   already did).

Test questions for these were added to real_questions.csv and
staff_questions.csv before the examples were written. An example that is
already in training, is a test question, or shares half or more of its
words with a test question is refused.

Backups are written first. Run, then retrain:
    python add_maternal_page_two.py
    python train.py
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

RESIDENT_FIL = (
    "May maternal records module para sa authorized health staff.\n\n"
    "• Hiwalay na record bawat pagbubuntis, kasama ang antepartum visits, mga supplement na ibinigay "
    "(Td, iron, calcium, iodine, deworming), laboratory at ultrasound, panganganak (delivery) at postpartum visits.\n"
    "• May printable na form, pero draft pa ito habang hinihintay ang official template.\n\n"
    "Makipag-ugnayan sa health staff para sa registration o kopya. Hindi nakikita ng chatbot ang clinical details."
)

RESIDENT_EN = (
    "The maternal records module is for authorized health staff.\n\n"
    "• Each pregnancy has its own record, with antepartum visits, supplements given "
    "(Td, iron, calcium, iodine, deworming), laboratory and ultrasound results, the delivery and postpartum visits.\n"
    "• There is a printable form, but it is still a draft until the official template is confirmed.\n\n"
    "Contact health staff for registration or a copy. The chatbot cannot view clinical details."
)

STAFF_FIL = (
    "Buksan ang pasyente sa Health Records, tapos ang tab na Maternal records (sa babaeng pasyente lang).\n\n"
    "1. Gumawa ng hiwalay na maternal record bawat pagbubuntis at pindutin ang Save maternal record.\n"
    "2. Sa loob nito:\n"
    "• bawat check-up: Add antepartum visit\n"
    "• Td, FeSO4, CaCO3, iodine, deworming: Supplements given\n"
    "• ultrasound, CBC at blood type, urinalysis, RPR, HIV test, HBsAg: Laboratory and imaging tests\n"
    "• panganganak: Record the delivery (isang beses lang; LBW kapag mas mababa sa 2.5 kg ang timbang)\n"
    "• pagkatapos manganak: Add postpartum visit (lalabas lang kapag may delivery na)\n"
    "3. Mga pagtatama: Corrections and clarifications. Hindi binubura ang orihinal.\n\n"
    "Ang Print preview ay 2 pahina na may pirma ng midwife at nurse. Draft pa ito habang hinihintay ang official template."
)

STAFF_EN = (
    "Open the patient in Health Records, then the Maternal records tab (female patients only).\n\n"
    "1. Make a separate maternal record for each pregnancy and press Save maternal record.\n"
    "2. Inside it:\n"
    "• each check-up: Add antepartum visit\n"
    "• Td, FeSO4, CaCO3, iodine, deworming: Supplements given\n"
    "• ultrasound, CBC and blood type, urinalysis, RPR, HIV test, HBsAg: Laboratory and imaging tests\n"
    "• the birth: Record the delivery (once only; LBW when the weight is below 2.5 kg)\n"
    "• after the birth: Add postpartum visit (shown only once a delivery is recorded)\n"
    "3. Corrections: Corrections and clarifications. The original is kept.\n\n"
    "The Print preview has 2 pages with the midwife's and nurse's signatures. It is still a draft until the official template is confirmed."
)

EXAMPLES = {
    "health_maternal": [
        # Delivery
        "paano itala ang delivery sa maternal record",
        "saan ilalagay ang petsa ng panganganak",
        "record ng panganganak ng buntis",
        "nanganak na ang pasyente ano ang susunod na itatala",
        "timbang ng sanggol pagkapanganak saan ilalagay",
        "normal spontaneous delivery o cs saan pipiliin",
        "ilang beses pwede i-record ang delivery",
        "record a delivery in the maternal record",
        "record birth weight and type of delivery",
        "pasyenteng nanganak paano ilalagay sa system",
        # Postpartum
        "saan itatala ang postnatal visit",
        "pag-record ng check up pagkatapos manganak",
        "post partum visit ng nanay",
        "bakit wala ang form ng postpartum",
        "where do i put postnatal check ups",
        # Supplements
        "saan ilalagay ang iron at folic acid ng buntis",
        "paano itala ang ibinigay na calcium carbonate",
        "iodine capsule para sa nagbubuntis paano i-record",
        "pag-encode ng deworming tablet sa prenatal",
        "td at fe na ibinigay sa prenatal patient",
        "record iron and folic acid given to a pregnant patient",
        "maternal record supplements section",
        # Laboratory
        "laboratory result ng buntis",
        "saan ilalagay ang cbc at blood type ng buntis",
        "urinalysis ng prenatal patient",
        "may lugar ba para sa hiv screening ng pregnant",
        "result ng ultrasound sa pregnancy record",
        "where do lab results for pregnancy go",
        "how to log hbsag result",
        # Print and the whole form
        "page 2 ng maternal health record",
        "pirma ng nurse in charge sa maternal form",
        "nakatala ba sa barangay ang pagbubuntis at panganganak ko",
    ],
    # Questions about medicine or results stay with "ask a health worker".
    "health_no_advice": [
        "ilang tableta ng ferrous ang iinumin ko",
        "safe ba ang calcium habang buntis",
        "ano ang ibig sabihin ng abnormal na urinalysis ko",
        "is my baby's birth weight okay",
    ],
    # A child's vaccine stays with immunization records.
    "health_immunization_record": [
        "pag-record ng bakuna ng sanggol",
        "record a vaccine given to a child",
        "pag-encode ng vaccine ng infant",
        "naibigay na bakuna sa batang pasyente paano itala",
        "bcg ng bagong silang saan ire-record",
    ],
    # Picking up a ready document (unchanged topic; keeps its answer steady).
    "document_pickup": [
        "my certificate is ready, what do i do next",
    ],
}

MOVES = {
    ("account_access", "account_profile_settings"): [
        "paano mag-log out",
        "Paano maglogout pagkatapos gamitin ang account?",
        "How can I sign out of the resident portal?",
    ],
}

SIGN_OUT_FIL = (
    " Para mag-sign out, buksan ang parehong avatar menu at piliin ang Sign out"
    " (sa phone: Menu → Sign out)."
)


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def test_questions() -> list[str]:
    found = []
    for name, columns in (
        ("real_questions.csv", ("question",)),
        ("staff_questions.csv", ("question",)),
        ("followup_questions.csv", ("question", "previous")),
    ):
        path = BASE / name
        if path.exists():
            with path.open(encoding="utf-8-sig", newline="") as handle:
                for row in csv.DictReader(handle):
                    found += [row[c] for c in columns if row.get(c)]
    return found


def too_close(example: str, question: str) -> bool:
    a, b = set(key(example).split()), set(key(question).split())
    return bool(a | b) and len(a & b) / len(a | b) >= 0.5


def py_string(text: str) -> str:
    parts = re.split(r"(?<=\n)", text)
    return "(\n" + "\n".join("        " + json.dumps(p, ensure_ascii=False) for p in parts if p) + "\n    )"


def main():
    intents_path = BASE / "intents.json"
    data = json.loads(intents_path.read_text(encoding="utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"]}
    tests = test_questions()
    test_keys = {key(q) for q in tests}
    problems = []
    for tag, patterns in EXAMPLES.items():
        for pattern in patterns:
            if key(pattern) in existing:
                problems.append(f"already in training: {pattern}")
            if key(pattern) in test_keys:
                problems.append(f"is a test question: {pattern}")
            for question in tests:
                if too_close(pattern, question):
                    problems.append(f"too close to test question \"{question}\": {pattern}")
            existing.add(key(pattern))
    if problems:
        raise SystemExit("Nothing changed:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for name in ("intents.json", "english_responses.py", "staff_responses.py"):
        source = BASE / name
        backup = BASE / f"{source.stem}.before-maternal-page-two-{stamp}{source.suffix}"
        backup.write_bytes(source.read_bytes())

    # Log-out examples in one topic.
    for (source_tag, target_tag), patterns in MOVES.items():
        wanted = {key(p) for p in patterns}
        found = [p for p in by_tag[source_tag]["patterns"] if key(p) in wanted]
        if len(found) != len(patterns):
            raise SystemExit(f"Examples to move from {source_tag} were not found.")
        by_tag[source_tag]["patterns"] = [p for p in by_tag[source_tag]["patterns"] if key(p) not in wanted]
        by_tag[target_tag]["patterns"].extend(found)

    profile = by_tag["account_profile_settings"]["responses"]
    if len(profile) != 1 or "Sign out" in profile[0]:
        raise SystemExit("account_profile_settings answer is not as expected.")
    profile[0] = profile[0].rstrip() + SIGN_OUT_FIL

    # 1. Resident answer (Filipino) and examples.
    by_tag["health_maternal"]["responses"] = [RESIDENT_FIL]
    for tag, patterns in EXAMPLES.items():
        by_tag[tag]["patterns"].extend(patterns)
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    # 2. Resident answer (English).
    english_path = BASE / "english_responses.py"
    source = english_path.read_bytes().decode("utf-8")
    crlf = "\r\n" in source
    source = source.replace("\r\n", "\n")
    pattern = re.compile(r'(\n    "health_maternal": )\((?:\n        [^\n]*)+\n    \),')
    if len(pattern.findall(source)) != 1:
        raise SystemExit("English health_maternal answer not found once.")
    source = pattern.sub(lambda m: m.group(1) + py_string(RESIDENT_EN) + ",", source)
    old_sign_out = "and choose Sign out."
    if source.count(old_sign_out) != 1:
        raise SystemExit("English sign-out sentence not found once.")
    source = source.replace(old_sign_out, "and choose Sign out (on a phone: Menu → Sign out).")
    if crlf:
        source = source.replace("\n", "\r\n")
    english_path.write_bytes(source.encode("utf-8"))

    # 3. Staff answer (Filipino and English).
    staff_path = BASE / "staff_responses.py"
    source = staff_path.read_bytes().decode("utf-8")
    crlf = "\r\n" in source
    source = source.replace("\r\n", "\n")
    pattern = re.compile(r'(\n    "health_maternal": \{\n)(?:        [^\n]*\n)+?(    \},)')
    if len(pattern.findall(source)) != 1:
        raise SystemExit("Staff health_maternal answer not found once.")
    block = (
        '        "fil": ' + py_string(STAFF_FIL).replace("\n    )", "\n        )").replace("\n        \"", "\n            \"") + ",\n"
        '        "en": ' + py_string(STAFF_EN).replace("\n    )", "\n        )").replace("\n        \"", "\n            \"") + ",\n"
    )
    source = pattern.sub(lambda m: m.group(1) + block + m.group(2), source)
    if crlf:
        source = source.replace("\n", "\r\n")
    staff_path.write_bytes(source.encode("utf-8"))

    added = sum(len(p) for p in EXAMPLES.values())
    print(f"Answers updated; {added} examples added. Backups: *.before-maternal-page-two-{stamp}.*")


if __name__ == "__main__":
    main()

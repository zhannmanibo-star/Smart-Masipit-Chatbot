"""
SMART MASIPIT update, December 12, 2026: the Treasurer works on document
payments only.

What changed in the system:

* The Cashbook (hand-written collections and disbursements) and the
  Financial report are gone from the Treasurer panel.
* The Treasurer records the Official Receipt (OR) of document fees in
  Document payments, can void a wrong OR there (Recently settled -> Void OR,
  with a reason), and sees the Payments report (document fees by month,
  document and payment method, with a CSV download).

What the assistant now says about it:

1. New answers for treasury (residents and staff) and payment_info (staff),
   and a new suggestion label for treasury.
2. The treasury examples about the Cashbook, disbursements and the
   Financial report are taken out; examples about voiding a wrong OR and
   the Payments report are added.
3. Test questions about the Cashbook are taken out of staff_questions.csv
   (the feature is gone); new test questions are added before the examples
   are checked against them.

Backups are written first. Run, then retrain:
    python update_treasury_payments.py
    python train.py
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

RESIDENT_TREASURY = (
    "Ang Barangay Treasurer ang tumatanggap ng bayad sa dokumento at nagbibigay ng Official Receipt (OR).\n"
    "\n"
    "• Magbayad kapag Approved na ang request: sa barangay hall, cash o GCash / Maya sa account ng barangay.\n"
    "• Hingin ang OR; hindi ire-release ang dokumento hangga't hindi bayad.\n"
    "• Para sa ibang tanong tungkol sa pondo ng barangay, magtanong sa barangay office.",
    "The Barangay Treasurer receives document fees and gives the Official Receipt (OR).\n"
    "\n"
    "• Pay once the request is Approved: at the barangay hall, in cash or by GCash / Maya to the barangay's account.\n"
    "• Ask for the OR; the document is not released until it is paid.\n"
    "• For other questions about barangay funds, ask at the barangay office.",
)

STAFF = {
    "treasury": (
        "Sa Treasurer panel, bayad sa dokumento lang ang trabaho:\n"
        "\n"
        "• Document payments: itala ang OR ng mga approved na hindi pa bayad (Cash, GCash o Maya), o gawing libre na may dahilan.\n"
        "• Maling OR: sa Recently settled, pindutin ang Void OR at ilagay ang dahilan. Babalik ito sa To collect para maitala ang tamang OR. Hindi na mavo-void kapag na-release na.\n"
        "• Payments report: nakolekta bawat buwan, bawat dokumento at paraan ng bayad, may CSV.\n"
        "• Document fees at GCash / Maya: halaga bawat kopya at account ng barangay.\n"
        "\n"
        "Treasurer lang ang nakakapagtala at nakakapag-void; nakikita ito ng Punong Barangay at administrator.",
        "In the Treasurer panel the work is document payments only:\n"
        "\n"
        "• Document payments: record the OR for approved requests that are not paid (Cash, GCash or Maya), or give one free with a reason.\n"
        "• Wrong OR: under Recently settled, press Void OR and give the reason. It goes back to To collect so you can record the right OR. It cannot be voided once the document is released.\n"
        "• Payments report: fees collected by month, document and payment method, with a CSV download.\n"
        "• Document fees and GCash / Maya: the fee per copy and the barangay's account.\n"
        "\n"
        "Only the Treasurer records and voids; the Punong Barangay and administrator can view.",
    ),
    "payment_info": (
        "Itinatakda ang fee sa Document fees (bawat kopya; Secretary o Treasurer). Binabayaran ito pagkatapos ng approval.\n"
        "\n"
        "1. Buksan ang Document payments. Nandoon ang mga approved na hindi pa bayad.\n"
        "2. Piliin ang paraan: Cash, GCash o Maya (ilagay ang reference number mula sa app ng barangay).\n"
        "3. Ilagay ang OR number at petsa, tapos i-save. Kapag mali ang OR, i-void ito sa Recently settled na may dahilan.\n"
        "\n"
        "Puwedeng gawing libre na may dahilan (Free of charge). Hindi mare-release ang dokumentong hindi pa bayad. Ang kabuuan ay nasa Payments report.",
        "The fee is set in Document fees (per copy; Secretary or Treasurer). It is paid after approval.\n"
        "\n"
        "1. Open Document payments. Approved requests that are not paid are listed there.\n"
        "2. Choose how it was paid: Cash, GCash or Maya (enter the reference number from the barangay's app).\n"
        "3. Enter the OR number and date, then save. If the OR is wrong, void it under Recently settled with a reason.\n"
        "\n"
        "It can be given free with a reason (Free of charge). A document that is not paid cannot be released. Totals are in the Payments report.",
    ),
}

LABEL = ("Ano ang ginagawa ng Treasurer sa system?", "What does the Treasurer do in the system?")

# Treasury examples about features that are gone.
GONE = re.compile(r"cashbook|disbursement|financial report|cash on hand|void entry|itala ang gastos")

EXAMPLES = {
    "treasury": [
        "paano i-void ang maling OR",
        "naitala ko ang bayad sa ibang tao",
        "maling official receipt ang nailagay",
        "saan ang payments report",
        "magkano na ang nakolekta ngayong buwan",
        "ulat ng mga bayad sa dokumento",
        "total na koleksyon ng fees ng treasurer",
        "how do i void a wrong OR",
        "i entered the wrong receipt number",
        "where is the payments report",
        "how much did we collect this month",
        "download the payments csv",
    ],
}

# Test questions about the Cashbook: the feature is gone.
STAFF_TESTS_GONE = {
    "paano mag lagay ng bagong collection sa cashbook",
    "how do i add a disbursement",
    "cashbook",
}

STAFF_TESTS = [
    ("mali yung OR number na nailagay ko paano palitan", "treasury"),
    ("san makikita kabuuang nakolekta sa documents", "treasury"),
    ("void receipt treasurer", "treasury"),
]


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def rewrite_tests(name: str, drop: set[str], rows) -> tuple[int, int]:
    path = BASE / name
    raw = path.read_bytes().decode("utf-8-sig")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    header, body = lines[0], [line for line in lines[1:] if line != ""]
    drop_keys = {key(q) for q in drop}
    kept = [line for line in body if key(next(csv.reader([line]))[0]) not in drop_keys]
    present = {key(next(csv.reader([line]))[0]) for line in kept}
    new = [(q, t) for q, t in rows if key(q) not in present]
    kept += [f"\"{q}\",{t}" for q, t in new]
    path.write_bytes((nl.join([header] + kept) + nl).encode("utf-8"))
    return len(body) - (len(kept) - len(new)), len(new)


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


def py_string(text: str, indent: str = "        ") -> str:
    parts = re.split(r"(?<=\n)", text)
    close = indent[:-4]
    return "(\n" + "\n".join(indent + json.dumps(p, ensure_ascii=False) for p in parts if p) + "\n" + close + ")"


def read(path: Path) -> tuple[str, bool]:
    source = path.read_bytes().decode("utf-8")
    return source.replace("\r\n", "\n"), "\r\n" in source


def write(path: Path, source: str, crlf: bool) -> None:
    path.write_bytes((source.replace("\n", "\r\n") if crlf else source).encode("utf-8"))


def staff_block(fil: str, en: str) -> str:
    return (
        '        "fil": ' + py_string(fil, "            ") + ",\n"
        '        "en": ' + py_string(en, "            ") + ",\n"
    )


def main():
    intents_path = BASE / "intents.json"
    data = json.loads(intents_path.read_text(encoding="utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    if any(key(p) == key(EXAMPLES["treasury"][0]) for p in by_tag["treasury"]["patterns"]):
        raise SystemExit("The treasury update is already there; nothing changed.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for name in ("intents.json", "english_responses.py", "staff_responses.py", "suggestion_labels.py", "staff_questions.csv"):
        source = BASE / name
        (BASE / f"{source.stem}.before-treasury-payments-{stamp}{source.suffix}").write_bytes(source.read_bytes())

    # Test questions first, so the examples are checked against them.
    dropped, added_tests = rewrite_tests("staff_questions.csv", STAFF_TESTS_GONE, STAFF_TESTS)

    removed = [p for p in by_tag["treasury"]["patterns"] if GONE.search(p.lower())]
    kept = [p for p in by_tag["treasury"]["patterns"] if not GONE.search(p.lower())]

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"] if intent["tag"] != "treasury"} | {key(p) for p in kept}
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
        for name in ("intents.json", "english_responses.py", "staff_responses.py", "suggestion_labels.py", "staff_questions.csv"):
            source = BASE / name
            source.write_bytes((BASE / f"{source.stem}.before-treasury-payments-{stamp}{source.suffix}").read_bytes())
        raise SystemExit("Nothing changed (files restored):\n  " + "\n  ".join(problems))

    # 1. intents.json: Filipino resident answer and examples.
    by_tag["treasury"]["patterns"] = kept + EXAMPLES["treasury"]
    by_tag["treasury"]["responses"] = [RESIDENT_TREASURY[0]]
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    # 2. English resident answer.
    english_path = BASE / "english_responses.py"
    source, crlf = read(english_path)
    pattern = re.compile(r'(\n    "treasury": )\((?:\n        [^\n]*)+\n    \),')
    if len(pattern.findall(source)) != 1:
        raise SystemExit("English treasury answer not found once.")
    source = pattern.sub(lambda m: m.group(1) + py_string(RESIDENT_TREASURY[1]) + ",", source)
    write(english_path, source, crlf)

    # 3. Staff answers.
    staff_path = BASE / "staff_responses.py"
    source, crlf = read(staff_path)
    for tag, (fil, en) in STAFF.items():
        pattern = re.compile(r'(\n    "' + tag + r'": \{\n)(?:        [^\n]*\n)+?(    \},)')
        if len(pattern.findall(source)) != 1:
            raise SystemExit(f"Staff {tag} answer not found once.")
        source = pattern.sub(lambda m: m.group(1) + staff_block(fil, en) + m.group(2), source)
    write(staff_path, source, crlf)

    # 4. Suggestion label.
    labels_path = BASE / "suggestion_labels.py"
    source, crlf = read(labels_path)
    old = '    "treasury": ("Ano ang Cashbook ng barangay?", "What is the barangay Cashbook?"),'
    if source.count(old) != 1:
        raise SystemExit("Treasury label not found once.")
    source = source.replace(old, '    "treasury": (' + json.dumps(LABEL[0], ensure_ascii=False) + ", " + json.dumps(LABEL[1]) + "),")
    write(labels_path, source, crlf)

    print(f"Staff test questions: {dropped} removed (Cashbook), {added_tests} added.")
    print(f"Treasury examples: {len(removed)} removed, {len(EXAMPLES['treasury'])} added.")
    print("Removed: " + "; ".join(removed))
    print(f"Backups: *.before-treasury-payments-{stamp}.*")


if __name__ == "__main__":
    main()

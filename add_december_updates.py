"""
SMART MASIPIT updates, December 5 to 7, 2026.

What changed in the system, and what the assistant now says about it:

* Document fees: set by the barangay and shown on the request form (per
  copy). The resident pays after approval, at the barangay hall in cash or
  by GCash / Maya to the barangay's account; the Treasurer records the
  Official Receipt. Online gateways are off.
* A resident can cancel a request online while it is Submitted or Under
  review. "Cancelled" is a status.
* One open request per document. Number of copies on the request form
  (the fee is per copy); staff can change it before payment; a released
  request has "Request another copy". After release staff see only a file
  copy of the certificate.
* Residents: health workers (BHW) can register a resident during a house
  visit; one person has one record (the duplicate check also finds "Ma." /
  "Maria", a missing second name, a typo, "Jr."); a record added by a BHW is
  checked by the Secretary; when the person later makes an account, the
  account is linked to that same record. There is a Suffix field (Jr., Sr.,
  II to V) on the forms and the sign-up.

1. A new topic, document_copies, with its examples, Filipino and English
   answers, a staff answer and a suggestion label.
2. New answers for payment_info, document_cancel, document_status,
   document_request_process, census_registration, census_duplicate_check
   and health_patient_record (residents), and for document_request_process,
   census_registration, health_patient_record and treasury (staff). New
   staff answers for payment_info and census_duplicate_check.
3. A few examples so questions about paying by GCash at the hall,
   cancelling online and a BHW record reach the right topic.

Test questions were added to real_questions.csv and staff_questions.csv
before the examples were written. An example that is already in training,
is a test question, or shares half or more of its words with a test
question is refused.

Backups are written first. Run, then retrain:
    python add_december_updates.py
    python train.py
"""

import csv
import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

# --- Resident answers ---------------------------------------------------

RESIDENT = {
    "payment_info": (
        "Ang bayad sa dokumento ay itinatakda ng barangay at makikita sa request form bago ipasa "
        "(bawat kopya). Kapag \"Free\" ang nakalagay, walang bayad.\n\n"
        "• Magbabayad lamang kapag Approved na ang request; may abiso kayo.\n"
        "• Sa barangay hall magbayad: cash, o GCash / Maya sa account ng barangay. Walang dagdag na singil.\n"
        "• Ang Treasurer ang magbibigay ng Official Receipt (OR). Hindi ire-release ang dokumento hangga't hindi bayad.\n\n"
        "Kapag may bukas kang request, makikita sa ibaba kung may babayaran pa.",
        "The document fee is set by the barangay and is shown on the request form before you submit "
        "(per copy). \"Free\" means there is no fee.\n\n"
        "• Pay only once the request is Approved; you will be notified.\n"
        "• Pay at the barangay hall: in cash, or by GCash / Maya to the barangay's account. No extra fee.\n"
        "• The Treasurer gives you an Official Receipt (OR). The document is not released until it is paid.\n\n"
        "If you have an open request, what you still have to pay is shown below.",
    ),
    "document_cancel": (
        "Puwede ninyong i-cancel ang request habang Submitted o Under review pa ito.\n\n"
        "1. Buksan ang request sa My Document Requests.\n"
        "2. Pindutin ang Cancel this request at kumpirmahin.\n\n"
        "• Kapag Approved na, hindi na ito maka-cancel online; makipag-ugnayan sa barangay office o gamitin ang \"Itanong sa barangay staff\".\n"
        "• Pickup time lang ang papalitan? Change pickup time o Remove my pickup time sa parehong page.\n"
        "• Puwede kayong mag-request ulit anumang oras.",
        "You can cancel a request while it is still Submitted or Under review.\n\n"
        "1. Open the request in My Document Requests.\n"
        "2. Press Cancel this request and confirm.\n\n"
        "• Once it is Approved, it can no longer be cancelled online; contact the barangay office or use \"Ask barangay staff\".\n"
        "• Only the pickup time? Use Change pickup time or Remove my pickup time on the same page.\n"
        "• You can file a new request anytime.",
    ),
    "document_status": (
        "Buksan ang My Document Requests para makita ang actual status ng inyong request: Submitted, "
        "Under review, Approved, Rejected, Ready for release, Released, Cancelled, o Closed — Not released. "
        "Ang Approved ay para sa document preparation pa lamang (at ito ang oras para magbayad kung may fee). "
        "Kapag naka-sign in ka bilang resident, makikita sa ibaba ng sagot na ito ang mga bukas mong request.",
        "Open My Document Requests to view your actual request status: Submitted, Under review, Approved, "
        "Rejected, Ready for release, Released, Cancelled, or Closed — Not released. Approved means the "
        "request is approved for document preparation (and it is time to pay if there is a fee); it does "
        "not yet mean the document is ready for pickup. When you are signed in as a resident, your open "
        "requests are shown below this answer.",
    ),
    "document_request_process": (
        "Magsumite online gamit ang approved resident account, o magpa-encode ng walk-in request sa barangay hall.\n\n"
        "1. Piliin ang dokumento, ilang kopya, at ang layunin. Makikita ang bayad bago ipasa.\n"
        "2. Rereview-hin ito ng barangay at aaprubahan o tatanggihan.\n"
        "3. Kapag Approved, magbayad sa barangay hall kung may fee; ihahanda ng staff ang dokumento.\n"
        "4. Hintayin ang Ready for release, pumili ng pickup time, at dalhin ang valid ID.\n\n"
        "Isang bukas na request lang bawat dokumento. Para sa isa pang kopya ng na-release na, gamitin ang Request another copy.",
        "Submit online with an approved resident account, or ask staff to encode a walk-in request at the barangay hall.\n\n"
        "1. Choose the document, how many copies, and the purpose. The fee is shown before you submit.\n"
        "2. The barangay reviews it and approves or rejects it.\n"
        "3. Once Approved, pay at the barangay hall if there is a fee; staff prepare the document.\n"
        "4. Wait for Ready for release, choose a pickup time, and bring a valid ID.\n\n"
        "One open request per document. For another copy of a released document, use Request another copy.",
    ),
    "document_copies": (
        "Puwedeng humingi ng higit sa isang kopya sa iisang request.\n\n"
        "• Sa request form, ilagay ang bilang sa Ilang kopya (1 kung wala). May hangganan na itinakda ng barangay; "
        "kung mas marami ang kailangan, sa barangay hall na mag-request.\n"
        "• Ang bayad ay bawat kopya, halimbawa ₱50 × 3 = ₱150. Lalabas ang kabuuan bago ipasa.\n"
        "• Kapag nakuha na ang dokumento at kailangan pa ng isa, buksan ito sa My Document Requests at pindutin "
        "ang Humingi ng isa pang kopya. Bagong request ito na pareho ang detalye; susuriin at babayaran ulit.\n"
        "• Kailangang baguhin ang bilang bago magbayad? Sabihin sa barangay staff.",
        "You can ask for more than one copy in one request.\n\n"
        "• On the request form, enter the number under Number of copies (1 if you need one). The barangay sets a "
        "limit; for more, request at the barangay hall.\n"
        "• The fee is per copy, for example ₱50 × 3 = ₱150. The total is shown before you submit.\n"
        "• If you already received the document and need another, open it in My Document Requests and press "
        "Request another copy. It is a new request with the same details; it is checked and paid again.\n"
        "• Need a different number before paying? Tell the barangay staff.",
    ),
    "census_registration": (
        "Magkaiba ang resident registry record at online account. Ang Secretary, ang barangay staff, at ang "
        "health worker (BHW) sa pagbabahay-bahay ay puwedeng magdagdag ng resident record kahit walang online account ang tao.\n\n"
        "• Isang record lang bawat tao: sinusuri ng system kung nasa listahan na kayo.\n"
        "• Kapag gumawa kayo ng account mamaya, iuugnay ito ng barangay sa parehong record pagkatapos ng verification.\n"
        "• May Suffix (Jr., Sr., III) sa form kung bahagi ito ng pangalan.",
        "A resident registry record and an online account are different. The Secretary, barangay staff, and the "
        "health worker (BHW) on house visits can add a resident record even if the person has no online account.\n\n"
        "• One record per person: the system checks whether you are already listed.\n"
        "• If you make an account later, the barangay links it to that same record after verification.\n"
        "• There is a Suffix field (Jr., Sr., III) on the form if it is part of the name.",
    ),
    "census_duplicate_check": (
        "Isang record lang dapat bawat tao. Bago mag-save, hinahanap ng system ang kaparehong record kahit iba ang "
        "pagkakasulat: \"Ma.\" at \"Maria\", walang pangalawang pangalan, may Jr., o maliit na typo.\n\n"
        "• Kapag halos tiyak na pareho, hindi gagawa ng bagong record; ang dating record ang gagamitin.\n"
        "• Kapag na-register na kayo ng BHW at gumawa kayo ng account, iuugnay ang account sa parehong record.\n"
        "• May napansin kayong dalawang record ninyo? Sabihin sa barangay office para maayos ng Secretary.",
        "There should be one record per person. Before saving, the system looks for the same person even when "
        "the name is written differently: \"Ma.\" and \"Maria\", a missing second name, a Jr., or a small typo.\n\n"
        "• When it is almost surely the same person, no new record is made; the existing one is used.\n"
        "• If a BHW already registered you and you make an account, the account is linked to that same record.\n"
        "• Noticed two records of yours? Tell the barangay office so the Secretary can fix it.",
    ),
    "health_patient_record": (
        "Maaaring mag-register ng patient ang health worker (BHW), kahit sa pagbabahay-bahay at kahit walang online "
        "account ang pasyente. Hahanapin muna ang existing resident record; kung wala, idadagdag ang resident at "
        "patient record matapos ma-verify ang impormasyon. Hindi ito gagawa ng dobleng record, at sinusuri ito "
        "ng Secretary. Hindi rin ito awtomatikong gumagawa ng online account.",
        "The health worker (BHW) can register a patient, including on house visits and even without an online "
        "resident account. They first look for an existing resident record; if there is none, they add the "
        "resident and patient record after verifying the information. It does not make a second record of the "
        "same person, and the Secretary checks it. It does not create an online account.",
    ),
}

# --- Staff answers ------------------------------------------------------

STAFF = {
    "document_request_process": (
        "Sa Document Processing, buksan ang request at sundan ang mga hakbang: Start review, Approval decision "
        "(approve o reject na may dahilan), Prepare certificate, Mark ready for release, at Record actual release. "
        "Para sa residenteng pumunta sa barangay hall, gamitin ang walk-in request.\n\n"
        "• Copies: kung iba ang kailangang bilang, gamitin ang Change copies bago magbayad (sumusunod ang fee).\n"
        "• Ang printout ay may \"Copy 1 of N\" sa bawat kopya.\n"
        "• Pagkatapos ng release, File copy na lang ang mabubuksan (hindi valid; nakatala ang pagbukas).\n"
        "• Kailangan ng residente ng isa pang kopya? Another copy → New walk-in request with the same details.",
        "In Document Processing, open the request and follow the steps: Start review, the Approval decision "
        "(approve, or reject with a reason), Prepare certificate, Mark ready for release, and Record actual release. "
        "For residents who come to the barangay hall, use a walk-in request.\n\n"
        "• Copies: if a different number is needed, use Change copies before payment (the fee follows).\n"
        "• The printout has \"Copy 1 of N\" on each copy.\n"
        "• After release only the File copy opens (not valid; opening it is logged).\n"
        "• The resident needs another copy? Another copy → New walk-in request with the same details.",
    ),
    "document_copies": (
        "Makikita sa request ang Copies at ang badge na Print N copies.\n\n"
        "• Change copies: puwede habang bukas ang request at hindi pa bayad. Ang fee ay sumusunod sa dating presyo "
        "bawat kopya; kinakansela ang hindi pa bayad na QR.\n"
        "• Ang hangganan para sa online request ay nasa Document fees → Copies per request (Secretary o Treasurer); "
        "sa walk-in, mas marami ang puwede.\n"
        "• Sa released na request: Another copy → New walk-in request with the same details.",
        "The request shows Copies and a Print N copies badge.\n\n"
        "• Change copies: possible while the request is open and not paid. The fee follows the price per copy "
        "from when it was sent; an unpaid QR is cancelled.\n"
        "• The limit for online requests is in Document fees → Copies per request (Secretary or Treasurer); "
        "walk-ins may ask for more.\n"
        "• On a released request: Another copy → New walk-in request with the same details.",
    ),
    "payment_info": (
        "Itinatakda ang fee sa Document fees (bawat kopya; Secretary o Treasurer). Binabayaran ito pagkatapos ng approval.\n\n"
        "1. Buksan ang Document payments. Nandoon ang mga approved na hindi pa bayad.\n"
        "2. Piliin ang paraan: Cash, GCash o Maya (ilagay ang reference number mula sa app ng barangay).\n"
        "3. Ilagay ang OR number at petsa, tapos i-save. Kusa itong naitatala sa Cashbook.\n\n"
        "Puwedeng gawing libre na may dahilan (Free of charge). Hindi mare-release ang dokumentong hindi pa bayad.",
        "The fee is set in Document fees (per copy; Secretary or Treasurer). It is paid after approval.\n\n"
        "1. Open Document payments. Approved requests that are not paid are listed there.\n"
        "2. Choose how it was paid: Cash, GCash or Maya (enter the reference number from the barangay's app).\n"
        "3. Enter the OR number and date, then save. It is recorded in the Cashbook by itself.\n\n"
        "It can be given free with a reason (Free of charge). A document that is not paid cannot be released.",
    ),
    "census_registration": (
        "Buksan ang Residents at piliin ang pagdagdag ng resident record. Ilagay ang pangalan, Suffix kung meron, "
        "birth date, sex, sitio at address.\n\n"
        "• Kapag halos tiyak na pareho ang tao, hindi ito ise-save; buksan ang lumang record. Kambal o talagang "
        "ibang tao? Secretary o Captain lang ang makakapagpatuloy, may dahilan na nakatala sa audit log.\n"
        "• Kapag posibleng pareho lang, i-check muna at lagyan ng tsek bago i-save.\n"
        "• Ang mga record na idinagdag ng BHW ay may Added by BHW · needs review: i-check at pindutin ang Mark reviewed.\n"
        "• Ang mga dating doble ay nasa Possible duplicates.",
        "Open Residents and add a resident record. Enter the name, a Suffix if any, birth date, sex, sitio and address.\n\n"
        "• When it is almost surely the same person, it is not saved; open the existing record. Twins or really "
        "someone else? Only the Secretary or Captain can continue, with a reason kept in the audit log.\n"
        "• When it is only possibly the same, check first and tick the box before saving.\n"
        "• Records added by a BHW show Added by BHW · needs review: check them and press Mark reviewed.\n"
        "• Older doubles are listed under Possible duplicates.",
    ),
    "census_duplicate_check": (
        "Iisang duplicate check ang gamit ng Residents, ng BHW at ng Account Approval: parehong birth date at "
        "apelyido, at tugmang pangalan (\"Ma.\"/\"Maria\", walang pangalawang pangalan, Jr., maliit na typo).\n\n"
        "• Para sa mga dating doble: Residents → Possible duplicates. Buksan ang dalawa, piliin ang itatabi, ilipat "
        "ang household o account, at hilingin sa Administrator na alisin ang isa.\n"
        "• Sa Account Approval, nasa itaas ng suggestions ang Very likely the same person; i-link ito imbes na gumawa ng bago.",
        "Residents, the BHW and Account Approval use one duplicate check: same birth date and last name, and a "
        "matching first name (\"Ma.\"/\"Maria\", a missing second name, Jr., a small typo).\n\n"
        "• For older doubles: Residents → Possible duplicates. Open both, choose the one to keep, move the household "
        "or account, and ask the Administrator to remove the other.\n"
        "• In Account Approval, Very likely the same person is at the top of the suggestions; link it instead of making a new one.",
    ),
    "health_patient_record": (
        "Buksan ang Health Records at pindutin ang + Register patient. Hanapin muna ang residente sa Find an "
        "existing resident.\n\n"
        "• Wala pang resident record (halimbawa sa pagbabahay-bahay)? Gamitin ang Patient has no resident record? "
        "Sinusuri ng system kung nasa listahan na ang tao; kapag halos tiyak na pareho, hindi ito ise-save.\n"
        "• Ang bagong record ay may marka para i-check ng Secretary; kapag gumawa ng account ang residente, "
        "iuugnay ito sa parehong record.\n"
        "• Sa patient profile: Consultations & BP, Health history, Immunizations at Maternal records.",
        "Open Health Records and press + Register patient. First look for the resident under Find an existing resident.\n\n"
        "• No resident record yet (for example on a house visit)? Use Patient has no resident record? The system "
        "checks whether the person is already listed; when it is almost surely the same person, it is not saved.\n"
        "• The new record is marked for the Secretary to check; if the resident later makes an account, it is "
        "linked to that same record.\n"
        "• On the patient profile: Consultations & BP, Health history, Immunizations and Maternal records.",
    ),
    "treasury": (
        "Buksan ang Cashbook sa menu. Sa Record an entry, piliin ang Collection o Disbursement, ilagay ang petsa, "
        "category, halaga, description, ang nagbayad o binayaran, at ang OR number, tapos Save entry. Hindi na "
        "maaaring i-edit o burahin ang entry: kung nagkamali, i-void ito na may dahilan at itala ulit. "
        "Treasurer lang ang nakakapagtala at nakakapag-void; nakikita ito ng Punong Barangay at administrator.\n\n"
        "• Bayad sa dokumento: itala sa Document payments; kusa itong pumapasok sa Cashbook.\n"
        "• Halaga bawat dokumento at bilang ng kopya: Document fees.\n"
        "• Buwanang buod: Financial report.",
        "Open Cashbook in the menu. Under Record an entry, choose Collection or Disbursement, enter the date, "
        "category, amount, description, who paid or was paid, and the OR number, then Save entry. Entries cannot "
        "be edited or deleted: if you make a mistake, void the entry with a reason and record it again. "
        "Only the Treasurer can record and void entries; the Punong Barangay and administrator can view them.\n\n"
        "• Document fees paid: record them in Document payments; they go into the Cashbook by themselves.\n"
        "• Fee per document and the copies limit: Document fees.\n"
        "• Monthly summary: Financial report.",
    ),
}

NEW_STAFF_AREAS = {
    "document_copies": "documents",
    "payment_info": "treasury",
    "census_duplicate_check": "residents",
}

NEW_TOPIC = "document_copies"
NEW_LABEL = ("Ilang kopya ang pwede kong i-request?", "How many copies can I request?")

EXAMPLES = {
    "document_copies": [
        "kulang ang isang kopya na naibigay sa akin",
        "isa pang original ng natanggap kong certificate",
        "doble kopya ng certificate para sa dalawang opisina",
        "kailangan ko ng 3 copies ng certificate of residency",
        "ilang kopya ang pwede sa isang request",
        "may limit ba ang copies na pwede kong i-request",
        "paano mag request ng maraming kopya",
        "dagdag na kopya ng indigency",
        "magkano kung tatlong kopya",
        "per copy ba ang bayad",
        "same price ba ang bawat kopya",
        "naubos na ang hawak kong certificate gusto ko ulit",
        "humingi ulit ng kopya ng na-release na dokumento",
        "request another copy",
        "can i get two copies of my barangay clearance",
        "how many copies can one request have",
        "i need extra copies for different employers",
        "is the fee charged per copy",
        "i already picked up my certificate but i need one more",
        "how do i order the same certificate again",
        "number of copies sa request form",
        "mali ang bilang ng kopya na nilagay ko",
        "gusto kong dagdagan ang copies bago magbayad",
        "maling dami ng copies ang nailagay",
        "lima ang kailangan kong kopya",
        "kopya para sa dalawang trabaho",
        "change the number of copies before paying",
        "more than ten copies needed",
        "duplicate copy of released certificate",
        "isa pang certified copy ng residency",
    ],
    "payment_info": [
        "tumatanggap ba ng e-wallet ang treasurer",
        "maya payment para sa clearance",
        "may official receipt ba pag nagbayad",
        "kailan ako magbabayad pagka approved",
        "can i pay with gcash at the counter",
    ],
    "health_maternal": [
        "log a birth in the pregnancy record",
        "enter delivery details for a mother",
    ],
    "document_pickup": [
        "handa nang kunin ang papel ko saan pupunta",
    ],
    "document_pickup_time": [
        "ilipat sa ibang araw ang pickup slot",
        "reschedule my pickup slot",
    ],
    "document_cancel": [
        "paano i cancel ang request na under review pa",
        "nagkamali ako ng request gusto ko itigil",
        "cancel button sa my document requests",
        "can i withdraw a request i just submitted",
    ],
    "census_duplicate_check": [
        "na-register na ako ng bhw tapos gagawa ako ng account doble ba",
        "magkakaroon ba ako ng bagong record kapag nag sign up ako",
        "nasa census na ako, gagawa pa ba ng panibagong record pag nag-account",
        "dalawa ang pangalan ko sa listahan ng residente",
        "ma. at maria magkaibang record ba",
        "bhw already listed me will my account make a new record",
    ],
    "census_registration": [
        "junior ako saan ko isusulat",
        "may suffix na sr o iii sa sign up",
        "listahan ng residenteng idinagdag ng health worker na kailangang i-check",
        "needs review na resident records",
        "mark reviewed sa residents",
        "may suffix ba sa registration form",
        "pwede ba ako i-register ng bhw sa bahay",
    ],
}

REAL_TESTS = [
    ("pwede ba dalawang kopya ng barangay clearance", "document_copies"),
    ("magkano po kung apat na kopya", "document_copies"),
    ("kailangan ko pa ng isang kopya ng residency na nakuha ko na", "document_copies"),
    ("how do i get an extra copy of my certificate", "document_copies"),
    ("ilang copies ang max sa online request", "document_copies"),
    ("pwede ba magbayad gcash sa barangay", "payment_info"),
    ("kailan po magbabayad ng fee", "payment_info"),
    ("pano po i cancel yung request ko kanina", "document_cancel"),
    ("bhw nag register sakin dati, pag gumawa ako account madodoble ba", "census_duplicate_check"),
    ("where do i put jr in my name when registering", "census_registration"),
]

STAFF_TESTS = [
    ("paano palitan ang number of copies ng request", "document_copies"),
    ("saan itatakda ang max na kopya", "document_copies"),
    ("paano itala ang bayad ng residente sa gcash", "payment_info"),
    ("saan makikita ang mga record na idinagdag ng bhw", "census_registration"),
    ("may doble na residente paano ayusin", "census_duplicate_check"),
]


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def add_tests(name: str, rows) -> int:
    path = BASE / name
    raw = path.read_bytes().decode("utf-8-sig")
    crlf = "\r\n" in raw
    present = {key(r["question"]) for r in csv.DictReader(raw.splitlines())}
    new = [(q, t) for q, t in rows if key(q) not in present]
    if not new:
        return 0
    nl = "\r\n" if crlf else "\n"
    text = raw if raw.endswith(("\n", "\r\n")) else raw + nl
    for question, tag in new:
        text += f"\"{question}\",{tag}{nl}"
    path.write_bytes(text.encode("utf-8"))
    return len(new)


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
    if NEW_TOPIC in by_tag:
        raise SystemExit(f"{NEW_TOPIC} is already there; nothing changed.")

    # Test questions first, so the examples are checked against them.
    added_real = add_tests("real_questions.csv", REAL_TESTS)
    added_staff = add_tests("staff_questions.csv", STAFF_TESTS)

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
        raise SystemExit("Nothing changed in the answers or examples:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for name in ("intents.json", "english_responses.py", "staff_responses.py", "suggestion_labels.py"):
        source = BASE / name
        (BASE / f"{source.stem}.before-december-updates-{stamp}{source.suffix}").write_bytes(source.read_bytes())

    # 1. intents.json: new topic, Filipino answers, examples.
    data["intents"].append({"tag": NEW_TOPIC, "patterns": [], "responses": [RESIDENT[NEW_TOPIC][0]]})
    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    for tag, (fil, _en) in RESIDENT.items():
        by_tag[tag]["responses"] = [fil]
    for tag, patterns in EXAMPLES.items():
        by_tag[tag]["patterns"].extend(patterns)
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    # 2. English resident answers.
    english_path = BASE / "english_responses.py"
    source, crlf = read(english_path)
    for tag, (_fil, en) in RESIDENT.items():
        if tag == NEW_TOPIC:
            continue
        pattern = re.compile(r'(\n    "' + tag + r'": )\((?:\n        [^\n]*)+\n    \),')
        if len(pattern.findall(source)) != 1:
            raise SystemExit(f"English {tag} answer not found once.")
        source = pattern.sub(lambda m: m.group(1) + py_string(en) + ",", source)
    anchor = '\n    "document_pickup_representative": ('
    if source.count(anchor) != 1:
        raise SystemExit("English anchor not found once.")
    source = source.replace(anchor, '\n    "' + NEW_TOPIC + '": ' + py_string(RESIDENT[NEW_TOPIC][1]) + ",\n" + anchor)
    write(english_path, source, crlf)

    # 3. Staff answers (replace or add) and their areas.
    staff_path = BASE / "staff_responses.py"
    source, crlf = read(staff_path)
    for tag, (fil, en) in STAFF.items():
        pattern = re.compile(r'(\n    "' + tag + r'": \{\n)(?:        [^\n]*\n)+?(    \},)')
        found = len(pattern.findall(source))
        if found == 1:
            source = pattern.sub(lambda m: m.group(1) + staff_block(fil, en) + m.group(2), source)
        elif found == 0 and tag in NEW_STAFF_AREAS:
            anchor = '\n}\n\nSTAFF_RESPONSES["admin_tools"]'
            if source.count(anchor) != 1:
                raise SystemExit("STAFF_RESPONSES end not found once.")
            source = source.replace(anchor, '\n    "' + tag + '": {\n' + staff_block(fil, en) + "    }," + anchor)
        else:
            raise SystemExit(f"Staff {tag} answer found {found} times.")
    for tag, area in NEW_STAFF_AREAS.items():
        if f'\n    "{tag}": "' in source.split("STAFF_AREAS = {", 1)[1]:
            continue
        source = source.replace("STAFF_AREAS = {\n", 'STAFF_AREAS = {\n    "' + tag + '": "' + area + '",\n', 1)
    write(staff_path, source, crlf)

    # 4. Suggestion label.
    labels_path = BASE / "suggestion_labels.py"
    source, crlf = read(labels_path)
    anchor = '    "document_cancel": ('
    if source.count(anchor) != 1:
        raise SystemExit("Label anchor not found once.")
    source = source.replace(
        anchor,
        '    "' + NEW_TOPIC + '": (' + json.dumps(NEW_LABEL[0], ensure_ascii=False) + ", " + json.dumps(NEW_LABEL[1]) + "),\n" + anchor,
    )
    write(labels_path, source, crlf)

    added = sum(len(p) for p in EXAMPLES.values())
    print(f"Test questions added: {added_real} resident, {added_staff} staff.")
    print(f"Answers updated; new topic {NEW_TOPIC}; {added} examples added. Backups: *.before-december-updates-{stamp}.*")


if __name__ == "__main__":
    main()

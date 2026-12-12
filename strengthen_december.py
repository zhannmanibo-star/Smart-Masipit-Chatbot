"""
SMART MASIPIT assistant, December 12, 2026: stronger on Taglish and
text-speak, and on the topics it was least sure about.

Before this update the model often knew the right topic but was not sure
enough to answer (it showed "did you mean" buttons instead). These new
examples are written in the ways residents and staff actually type:
Taglish, text-speak ("q", "b", "ung", "d2"), short and long questions, and
English. Questions that are not about SMART MASIPIT (taxes, bills, loans,
prices) are added to out_of_scope so they are refused instead of being
answered as a document fee.

Every example is checked first: it must not already be in intents.json and
must not be close to any test question (real_questions.csv,
staff_questions.csv, followup_questions.csv, exam_questions.csv), so the
test results stay honest.

Backup is written first. Run, then retrain:
    python strengthen_december.py
    python train.py
"""

import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

EXAMPLES = {
    "document_status": [
        "kumusta na po ang status ng clearance na pinasa ko",
        "musta na kaya ung request q nung isang araw",
        "na process na ba ang certificate na hiningi ko",
        "ilang araw kadalasan bago maaprubahan ang hiling kong papel",
        "under review pa rin hanggang ngayon ang request ko",
        "may nakalagay bang dahilan kung bakit tinanggihan",
        "nasaan ang reason kung bakit hindi tinanggap ang request",
        "is my barangay clearance approved already",
        "how long until my request gets reviewed",
        "where can i see why my request was declined",
        "ano na balita sa pinasang request ko",
        "submitted pa lang ang status ng papel ko normal ba",
        "nakabinbin pa ang request ko",
        "nasaang yugto na ang indigency na hiniling ko",
        "how many requests are still waiting for review",
        "listahan ng mga request na bago pa lang dumating",
    ],
    "document_pickup": [
        "tapos na raw ang papel ko kelan pwede kuhanin",
        "pwede ko na ba kunin kapag ready na ang status",
        "ano ang dadalhin sa pag claim ng clearance",
        "kailangan ko ba magdala ng id pag kukunin ang papel",
        "what do i need to bring to pick up my certificate",
        "it says my document can be claimed now what's next",
        "saan ko kukunin ang dokumento kapag tapos na",
        "approved na pero di pa pwede kunin bakit",
        "sino ang mga kukuha ng papeles bukas",
        "saan makikita ang listahan ng pickup para sa araw na ito",
        "paano itala na naibigay na ang certificate sa residente",
    ],
    "document_request_process": [
        "paano mag file ng request para sa certificate online",
        "saan ang button para mag request ng papel",
        "unang beses ko mag request paano ba",
        "submitting a barangay paper online steps",
        "steps sa pag request ng barangay certificate",
        "paano mag-apply ng certificate gamit ang account ko",
        "pag-apruba ng hiling na dokumento ng residente",
        "how do i mark a request ready for release",
    ],
    "health_maternal": [
        "nakatala ba sa sistema ang pagbubuntis ko",
        "nakarecord ba ang mga prenatal check up ko",
        "saan nakalista ang check up ko noong buntis ako",
        "naitala ba ng midwife ang pagsilang ng anak ko",
        "after giving birth checkups recorded po ba",
        "is my pregnancy record kept by the health center",
        "where do i record a delivery outcome",
        "saan itatala ang petsa ng panganganak ng pasyente",
        "saan ilalagay ang timbang ng sanggol pagkapanganak",
        "paano maglagay ng lab results ng buntis",
        "paano magdagdag ng postpartum checkup sa maternal record",
        "where is the field for the newborn weight",
        "saan ang prenatal visit form ng bhw",
    ],
    "health_consultation_history": [
        "saan makikita ang mga dati kong konsulta",
        "makikita ko ba online ang mga pagpapatingin ko",
        "where can i view my past consultations",
        "makikita ko ba ang mga naging check up ko dati",
        "bagong konsulta itatala ko saan",
    ],
    "health_immunization_record": [
        "nakalista ba online ang mga turok sa anak ko",
        "vaccine card ng bunso ko makikita ba dito",
        "where can i check my child's vaccines",
        "may record ba ng vaccine ng anak ko",
        "paano ilagay ang bakuna na ibinigay ngayong araw",
    ],
    "census_registration": [
        "kalilipat lang namin dito paano kami mailalagay sa registry",
        "gusto kong mapabilang sa talaan ng masipit",
        "iba ba ang account sa record ng residente",
        "may record na ba ako sa barangay kahit wala akong account",
        "i just moved in, how do i get registered as a resident",
        "is the resident record different from my login account",
        "pa census po kami bago lang dito",
        "mga bagong pangalang ipinasok ng health worker saan rerepasuhin",
        "paano i-review ang bagong record na galing sa bhw",
        "pagdagdag ng tao sa resident registry",
        "saan ilalagay ang jr o sr sa pangalan",
        "may suffix ba na field sa pag register",
    ],
    "census_requirements": [
        "anong mga detalye ang hihingin para ma register sa registry",
        "ano ang kailangan para mailagay sa talaan ng residente",
        "what information do i need for the resident registry",
        "anong impormasyon ang kailangan sa resident record",
    ],
    "census_duplicate_check": [
        "na register na ako ng bhw dati madodoble ba kung gagawa ako ng account",
        "dalawa ang record ko sa system ano gagawin",
        "bakit sinasabi na may kapareho akong record",
        "will i have two records if the bhw already added me",
        "paano pagsamahin ang dobleng record ng residente",
    ],
    "aid_programs": [
        "may bigayan ba ng relief ngayon",
        "may namimigay ba ng tulong ang brgy ngayon",
        "kasama ba kami sa mga nabigyan ng relief goods",
        "may food pack ba na ipapamigay ang barangay",
        "is there any aid being given out this month",
        "are we on the list for relief goods",
        "natanggap na ba ng household namin ang tulong",
        "paano itala ang relief na naibigay sa household",
    ],
    "account_change_email": [
        "paano baguhin ang email sa account ko",
        "mali ang na type kong email paano itama",
        "gusto ko gamitin ang bagong gmail ko sa account",
        "how do i change the email on my account",
        "wrong email address on my account how to fix",
        "palit email sa account",
        "hindi ko na ma open ang dating email ko pano papalitan",
    ],
    "ask_barangay_staff": [
        "pwede ba ipasa ang tanong ko sa tao sa barangay",
        "hindi mo masagot ipasa mo na lang sa staff",
        "gusto ko tao ang sumagot sa akin",
        "pag sumagot na ang kawani saan ko mababasa",
        "can a barangay employee answer my question instead",
        "how will i know when an employee has answered",
        "paano sagutin ang tanong na ipinasa ng residente",
    ],
    "notifications": [
        "magpapaalala ba kayo bago ang araw ng pagkuha",
        "may reminder ba bago ang pickup ko",
        "will i get a message when my certificate is ready",
        "paano ako makakatanggap ng abiso sa phone",
        "walang dumarating na notif sa cellphone ko",
        "paano i-on ang alerts sa phone",
    ],
    "privacy_my_data": [
        "pa export ng mga personal detalye ko na nakaimbak",
        "pwede ba i download ang personal data ko",
        "ayoko na gamitin to pa tanggal ng profile ko",
        "download everything you store about me",
        "pa delete ng account ko",
        "gaano katagal itatago ang mga picture ng id ko",
    ],
    "data_privacy": [
        "paano pinoprotektahan ang personal na impormasyon ko",
        "ligtas ba ang mga detalye ko sa website na ito",
        "is my personal information secure here",
        "sino ang may access sa personal na data ko",
    ],
    "treasury": [
        "saan napupunta ang ibinabayad sa barangay",
        "pangalan ng ingat-yaman",
        "who handles the money paid to the barangay",
        "nagkamali ako ng halaga sa naitalang bayad",
        "saan makikita ang total na nakolekta ngayong buwan",
        "paano i-void ang maling official receipt",
    ],
    "document_walk_in": [
        "personal na lang ako aakyat sa munisipyo ng barangay para mag apply",
        "pwede ba sa opisina na lang ako mag apply ng certificate",
        "wala akong cellphone pwede ba personal na lang",
        "can i just go to the barangay hall to request",
        "may residenteng walang account na nandito sa opisina",
    ],
    "app_install": [
        "pwede ko ba ilagay sa home screen ng phone ko",
        "may mada-download ba na app",
        "can i install this on my phone",
        "paano i-install ang website sa cellphone",
    ],
    "barangay_events": [
        "may mga aktibidad ba ang barangay sa darating na araw",
        "anong mga programa ng barangay ngayong buwan",
        "any barangay activities coming up",
        "kailan ang susunod na event ng barangay",
        "paano maglagay ng bagong aktibidad sa kalendaryo",
    ],
    "barangay_announcements": [
        "ano ang pinakahuling paalala ng brgy",
        "saan nakalagay ang mga paalala para sa residente",
        "any new notices from the barangay",
        "paano mag post ng abiso para sa mga residente",
    ],
    "account_pending": [
        "matagal na naka pending ang account ko",
        "kailan ma-aapprove ang account na ginawa ko",
        "nasaan ang listahan ng mga bagong nag sign up",
        "saan ko makikita ang mga account na kailangan i-verify",
    ],
    "account_password_reset": [
        "hindi ko na matandaan ang ginawa kong password",
        "hindi ko na tanda ang password",
        "cant remember my login password help",
        "pagpapalit ng password na hindi ko na maalala",
    ],
    "document_pickup_time": [
        "paano pumili ng oras kung kailan kukunin ang papel",
        "pwede ba palitan ang napiling araw ng pagkuha",
        "book a time to collect my certificate",
        "ilang slot kada oras ang pagkuha itatakda saan",
    ],
    "document_pickup_representative": [
        "pwede ba ipakuha sa nanay ko",
        "ang asawa ko ang kukuha ng certificate ko",
        "ipapakuha ko na lang sa pinsan ko",
        "can my sister pick up my clearance",
        "kailangan ba ng authorization letter kung iba ang kukuha",
    ],
    "document_cancel": [
        "maling dokumento ang napili ko pano bawiin",
        "hindi ko na kailangan ang request ko pa cancel",
        "can i withdraw my request",
        "paano tanggalin ang request na hindi ko na itutuloy",
    ],
    "document_for_dependent": [
        "menor de edad ang anak ko ako ba ang mag aapply para sa kanya",
        "para sa menor de edad kong anak ang certificate",
        "can i request a certificate for my child",
        "magulang ako pwede ba akong mag apply para sa bata",
    ],
    "account_identity_verification": [
        "anong mga identification card ang valid sa sign up",
        "pwede ba school id sa verification",
        "which ids are accepted for verification",
        "para saan ang picture ng mukha ko kasama ang id",
    ],
    "chatbot_capabilities": [
        "ano ang matutulong mo sa akin",
        "totoong tao ba kausap ko",
        "am i chatting with a human",
        "anong mga bagay ang alam mo",
    ],
    "health_no_advice": [
        "anong vitamins ang dapat inumin ng buntis",
        "anong syrup para sa sipon ng sanggol",
        "normal ba ang timbang na 2.5 kilo ng bagong silang",
        "is this blood pressure reading normal",
        "anong iinumin ko sa lagnat",
    ],
    "service_not_offered": [
        "nag-aaway kami ng kapitbahay saan magrereklamo",
        "saan magpapa blotter",
        "permit para sa negosyo saan inaayos",
        "can i file a complaint against my neighbor here",
    ],
    "barangay_officials": [
        "sino ang punong barangay ngayon",
        "listahan ng mga konsehal ng masipit",
        "paano magdagdag ng kagawad sa listahan ng opisyal",
    ],
    "admin_tools": [
        "paano bigyan ng staff role ang isang residente",
        "bagong cellphone ng bhw kaya hindi gumagana ang authenticator",
        "italaga ang residente bilang treasurer sa system",
    ],
    "out_of_scope": [
        "may babayaran ba akong amilyar sa bahay",
        "real property tax due date",
        "magkano ang buwis sa lupa",
        "paano magbayad ng amilyar online",
        "magkano ang bayarin sa meralco",
        "saan magbabayad ng bill sa kuryente",
        "magkano ang singil sa tubig ngayong buwan",
        "pautang naman kahit isang libo",
        "pahiram ng pera",
        "may loan ba kayo",
        "mahal ba ang bigas sa bayan",
        "presyo ng diesel ngayong linggo",
        "sino ang nanalo sa basketball kagabi",
        "score ng pba kagabi",
        "sagutan mo homework ko",
        "paano gumawa ng website gamit javascript",
        "ano ang magandang ulam ngayon",
        "sino ang iboboto ko",
        "magkano ang sss contribution",
        "paano kumuha ng philhealth id",
        "how much is the electricity bill",
        "can you lend me money",
        "write me a poem",
        "what is the price of rice today",
    ],
}


def key(text: str) -> str:
    return " ".join("".join(c for c in text.lower() if c.isalnum() or c == " ").split())


def too_close(example: str, question: str) -> bool:
    a, b = set(key(example).split()), set(key(question).split())
    return bool(a | b) and len(a & b) / len(a | b) >= 0.5


def test_questions() -> list[str]:
    found = []
    for name, columns in (
        ("real_questions.csv", ("question",)),
        ("staff_questions.csv", ("question",)),
        ("followup_questions.csv", ("question", "previous")),
        ("exam_questions.csv", ("question",)),
    ):
        path = BASE / name
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                found += [row[c] for c in columns if row.get(c)]
    return found


def main():
    intents_path = BASE / "intents.json"
    raw = intents_path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    first = EXAMPLES["document_status"][0]
    if any(key(p) == key(first) for p in by_tag["document_status"]["patterns"]):
        raise SystemExit("This update is already there; nothing changed.")

    existing = {key(p) for intent in data["intents"] for p in intent["patterns"]}
    tests = test_questions()
    problems = []
    for tag, patterns in EXAMPLES.items():
        if tag not in by_tag:
            problems.append(f"unknown topic: {tag}")
        for pattern in patterns:
            if key(pattern) in existing:
                problems.append(f"already in training: {pattern}")
            for question in tests:
                if too_close(pattern, question):
                    problems.append(f"too close to test question \"{question}\": {pattern}")
            existing.add(key(pattern))
    if problems:
        raise SystemExit("Nothing changed:\n  " + "\n  ".join(problems))

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    (BASE / f"intents.before-strengthen-{stamp}.json").write_bytes(raw)

    for tag, patterns in EXAMPLES.items():
        by_tag[tag]["patterns"] += patterns

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    print(f"Added {sum(map(len, EXAMPLES.values()))} examples to {len(EXAMPLES)} topics.")
    print(f"Backup: intents.before-strengthen-{stamp}.json")


if __name__ == "__main__":
    main()

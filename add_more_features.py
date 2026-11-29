"""
Teaches the chatbot the SMART MASIPIT features added in late November 2026:
phone (push) notifications and the pickup reminder, the Data privacy tools
(download my data, close my account, ID photos removed after 6 months),
the sign-in lock after many wrong passwords, the Treasurer's cashbook, and
the SB Member's Witnessed documents page.

Moves a few examples that belong to the new topics out of data_privacy and
account_access, so the two do not compete.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_more_features.py
    python train.py
English answers are in english_responses.py and staff answers in
staff_responses.py.
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"


NEW_INTENTS = {
    "notifications": {
        "responses": [
            "May tatlong paraan ng abiso ang SMART MASIPIT: ang 🔔 sa itaas ng page, "
            "email, at phone notification (push). Para i-on ang phone notification, "
            "buksan ang My profile, hanapin ang Phone notifications, pindutin ang "
            "Turn on, at piliin ang Allow kapag nagtanong ang browser. I-on ito sa "
            "bawat phone na ginagamit. Sa iPhone, pindutin muna ang Share at "
            "\"Add to Home Screen\", tapos buksan ang SMART MASIPIT mula sa Home "
            "Screen. Makakatanggap kayo ng abiso kapag ready na o hindi naaprubahan "
            "ang dokumento, kapag may emergency announcement ang barangay, at isang "
            "paalala mga isang araw bago ang piniling pickup time (ipinapadala lang "
            "mula 7 AM hanggang 8 PM). Kung walang dumarating, tingnan kung naka-block "
            "ang notifications sa browser settings at ang Spam folder ng email."
        ],
        "patterns": [
            "paano i-on ang notification",
            "paano mag on ng notif sa phone",
            "pano i-enable ang push notification",
            "saan makikita ang phone notifications",
            "may notification ba pag ready na ang dokumento ko",
            "magno-notify ba sa phone ko",
            "makakatanggap ba ako ng abiso sa cellphone",
            "bakit walang notif na dumadating sa phone ko",
            "hindi gumagana ang notification",
            "walang lumalabas na notification kahit naka on",
            "naka block daw ang notifications",
            "paano patayin ang notification",
            "paano i-off ang phone notifications",
            "ano yung bell sa taas",
            "para saan ang bell icon",
            "ano ang ibig sabihin ng pulang bilang sa bell",
            "may paalala ba bago ang pickup ko",
            "magre-remind ba kayo bago ang pickup",
            "may reminder ba ng pickup schedule",
            "kailan dadating ang pickup reminder",
            "bakit walang reminder na dumating",
            "paano gumana ang notification sa iphone",
            "hindi ko ma-on ang notif sa iphone",
            "kailangan bang naka install ang app para sa notification",
            "may abiso ba kapag may emergency sa barangay",
            "makakatanggap ba ako ng emergency alert",
            "kailangan ko bang buksan ang app para malaman kung ready na",
            "anong mga notification ang matatanggap ko",
            "how do i turn on notifications",
            "how do i enable push notifications",
            "can i get notified on my phone",
            "will i get a notification when my document is ready",
            "notifications are not working",
            "i am not getting any notifications",
            "how do i turn off phone notifications",
            "what is the bell icon for",
            "do you send a reminder before my pickup",
            "when will i get the pickup reminder",
            "how do notifications work on iphone",
            "will i get emergency alerts",
            "notif po pano",
            "pa on ng notif",
            "may reminder ba isang araw bago ang pickup",
            "do you remind me a day before pickup",
            "pickup reminder the day before",
            "gusto ko ng alert sa phone pag may bagong request",
            "notify me on my phone when a new account needs approval",
            "phone alerts for new requests",
            "alerts for new accounts to verify",
            "paano malalaman agad kung may bagong request",
        ],
    },
    "privacy_my_data": {
        "responses": [
            "Nasa My profile, sa Data privacy, ang inyong mga karapatan sa ilalim ng "
            "Data Privacy Act. Download my data: makakakuha kayo ng file ng inyong "
            "account, resident record, household at document requests; hihingin muna "
            "ang password. Hindi kasama ang health records; humingi ng kopya sa "
            "Barangay Health Center. Close my account: pindutin ang Request to close "
            "my account, ilagay ang password (at dahilan kung gusto), at ipadala. "
            "Ire-review ito ng barangay administrator, at maaari itong i-cancel "
            "habang pending. Kapag naaprubahan, hindi na makakapag-sign in, at "
            "buburahin ang email, password, profile photo at ID images. Mananatili "
            "sa barangay ang resident record, household, mga naibigay na dokumento "
            "at health records bilang opisyal na rekord. Ang ID photos at selfie ng "
            "account application ay kusang binubura 6 na buwan matapos itong "
            "maaprubahan o ma-reject."
        ],
        "patterns": [
            "paano mag-request na burahin ang data ko",
            "paano i-delete ang account ko",
            "gusto kong isara ang account ko",
            "paano mag close ng account",
            "pwede bang burahin ang account ko",
            "paano tanggalin ang account ko sa system",
            "ayoko na gamitin ang account ko paano isara",
            "paano i-cancel ang request na isara ang account",
            "nagbago isip ko ayoko na isara ang account",
            "ano mangyayari sa records ko pag sinara ang account",
            "mabubura ba ang resident record ko pag nag close ako",
            "paano makakuha ng kopya ng data ko",
            "paano i-download ang data ko",
            "pahingi ng kopya ng lahat ng data ko",
            "i want to close my account",
            "please close my account",
            "deactivate my account",
            "remove my account from the system",
            "request account deletion",
            "hanggang kailan itatago ang id ko",
            "gaano katagal nakatabi ang selfie ko",
            "itatabi nyo ba ang litrato ng id ko",
            "kailan mabubura ang litrato ng id ko",
            "export ng personal data ko",
            "saan ang download my data",
            "bakit hinihingi ang password bago mag download",
            "kasama ba ang health record sa download",
            "gaano katagal itatago ang id ko",
            "itatago niyo ba habambuhay ang id at selfie ko",
            "kailan buburahin ang id na inupload ko",
            "binubura ba ang selfie pagkatapos ma approve",
            "karapatan ko sa data privacy act",
            "how do i delete my account",
            "how do i close my account",
            "can i cancel my request to close my account",
            "what happens to my records if i close my account",
            "how do i download my data",
            "can i get a copy of my personal data",
            "how long do you keep my id photo",
            "is my selfie deleted after approval",
            "what are my rights under the data privacy act",
            "right to erasure",
            "pa delete ng account",
            "pano mag download ng data ko",
        ],
    },
    "account_login_locked": {
        "responses": [
            "Pansamantalang hinaharang ng SMART MASIPIT ang pag-sign in kapag maraming "
            "maling password, para hindi mahulaan ng iba ang account. Pagkatapos ng "
            "5 maling subok sa loob ng isang minuto, maghintay ng isang minuto. "
            "Pagkatapos ng 10 maling subok sa loob ng 15 minuto, maghintay ng hanggang "
            "15 minuto. Makikita sa login page kung ilang segundo pa bago makasubok "
            "ulit. Kusang natatanggal ang harang; hindi ito kailangang ipa-unlock sa "
            "barangay. Kung hindi na maalala ang password, gamitin ang Forgot your "
            "password sa halip na manghula. Huwag ibigay ang password sa chat."
        ],
        "patterns": [
            "na-lock ang account ko",
            "too many login attempts daw",
            "bakit ayaw ako papasukin sabi try again in seconds",
            "sabi try again in 60 seconds",
            "naharang ang login ko",
            "na block ako sa pag login",
            "bakit hindi na ako makapag login matapos magkamali",
            "ilang beses lang pwede magkamali ng password",
            "ilang minuto bago ako makapag login ulit",
            "gaano katagal ang lock ng account",
            "paano i-unlock ang account ko",
            "kailangan ko bang pumunta sa barangay para ma unlock",
            "nagkamali ako ng password ng maraming beses",
            "maraming beses ako nagkamali ng password ano gagawin",
            "naka lock ba ang account ko habambuhay",
            "may limit ba ang pag login",
            "bakit may countdown sa login page",
            "hinarang ako ng system sa login",
            "my account is locked",
            "it says too many login attempts",
            "how long until i can log in again",
            "how do i unlock my account",
            "i entered the wrong password too many times",
            "how many login attempts are allowed",
            "why is the login blocked",
            "login locked out",
            "na lock po",
            "locked out na ako",
        ],
    },
    "treasury": {
        "responses": [
            "Ang Barangay Treasurer ang nagtatala ng mga koleksyon (perang natanggap) "
            "at disbursement (perang ginastos) ng barangay sa Cashbook ng SMART "
            "MASIPIT, kasama ang Official Receipt (OR) number. Ang Treasurer, ang "
            "Punong Barangay at ang administrator lang ang nakakakita nito; hindi ito "
            "bahagi ng resident account. Para sa bayad ng dokumento, kumpirmahin sa "
            "barangay office ang halaga at humingi ng Official Receipt."
        ],
        "patterns": [
            "ano ang cashbook",
            "para saan ang cashbook",
            "sino ang may hawak ng pondo ng barangay",
            "saan nakatala ang koleksyon ng barangay",
            "paano mag record ng koleksyon",
            "paano mag encode ng collection",
            "paano mag record ng disbursement",
            "paano itala ang gastos ng barangay",
            "paano mag void ng entry",
            "mali ang na-encode kong halaga paano itama",
            "pwede bang i-edit ang entry sa cashbook",
            "pwede bang burahin ang entry sa cashbook",
            "saan ilalagay ang OR number",
            "official receipt number saan ilalagay",
            "paano makita ang financial report",
            "buwanang ulat ng pondo",
            "magkano ang cash on hand",
            "ano ang trabaho ng treasurer sa system",
            "treasurer ano pwede gawin",
            "pwede ko bang makita ang pondo ng barangay",
            "how do i record a collection",
            "how do i record a disbursement",
            "how do i void a cashbook entry",
            "can i edit a cashbook entry",
            "where is the financial report",
            "what is the cashbook",
            "who can see the barangay funds",
            "where do i put the official receipt number",
            "saan napupunta ang pondo ng barangay",
            "pwede bang makita ng residente ang gastos ng barangay",
            "transparency ng pera ng barangay",
            "mali ang halaga sa cashbook entry",
            "nagkamali ako sa amount ng collection",
            "wrong amount in a cashbook entry",
        ],
    },
    "witnessed_documents": {
        "responses": [
            "Ang Oath of Undertaking ay para sa First-Time Jobseeker at ipinapanumpa "
            "sa harap ng isang Kagawad (SB Member) bilang saksi. I-request ito sa "
            "document request form; ang barangay staff ang pipili ng Kagawad na "
            "saksi kapag inihahanda ang dokumento. Makikita ng napiling Kagawad ang "
            "mga Oath na sinaksihan niya sa Witnessed documents sa menu."
        ],
        "patterns": [
            "ano ang witnessed documents",
            "saan makikita ang mga sinaksihan ko",
            "saan ko makikita ang oath na pinirmahan ko bilang saksi",
            "ako ba ang witness sa oath of undertaking",
            "paano malalaman kung ako ang saksi",
            "sino ang saksi sa oath of undertaking",
            "sino ang pumipili ng kagawad na witness",
            "kagawad ako ano ang makikita ko sa system",
            "sb member ano ang magagawa ko sa system",
            "bakit walang laman ang witnessed documents",
            "mali ang pangalan sa oath na sinaksihan ko",
            "pwede ko bang i-edit ang witnessed document",
            "listahan ng first time jobseeker na sinaksihan ko",
            "saksi ng first time jobseeker oath",
            "kailangan ba ng saksi sa oath",
            "where are the documents i witnessed",
            "what is witnessed documents",
            "who picks the witness for the oath of undertaking",
            "i am an sb member what can i see",
            "how do i know if i was the witness",
            "why is my witnessed documents list empty",
            "kagawad witness oath list",
        ],
    },
}


# More examples for existing topics, so the new topics do not take them.
EXTRA_PATTERNS = {
    "account_access": [
        "hindi ako maka-login sa account ko",
        "di makapag sign in sa smart masipit",
        "paano mag log in",
        "cannot sign in to my account",
    ],
    "data_privacy": [
        "sino ang may access sa data ko",
        "sino-sino ang nakakakita ng impormasyon ko",
    ],
}


# Examples now answered by a new topic.
MOVED_PATTERNS = {
    "data_privacy": ["paano mag-request na burahin ang data ko"],
    "account_access": ["na-lock ang account ko"],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    for tag in NEW_INTENTS:
        if tag in by_tag:
            raise SystemExit(f"{tag} already exists; this script was already applied.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-more-features-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    for tag, patterns in MOVED_PATTERNS.items():
        drop = {p.casefold() for p in patterns}
        by_tag[tag]["patterns"] = [p for p in by_tag[tag]["patterns"] if p.casefold() not in drop]

    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    for tag, patterns in EXTRA_PATTERNS.items():
        for pattern in patterns:
            key = pattern.casefold().strip()
            if key not in seen:
                seen.add(key)
                by_tag[tag]["patterns"].append(pattern)

    for tag, spec in NEW_INTENTS.items():
        patterns = []
        for pattern in spec["patterns"]:
            key = pattern.casefold().strip()
            if key in seen:
                raise SystemExit(f"Example already used by another topic: {pattern}")
            seen.add(key)
            patterns.append(pattern)

        data["intents"].append({
            "tag": tag,
            "patterns": patterns,
            "responses": spec["responses"],
        })

    # Same format as the original file: 2-space indent, UTF-8, CRLF line endings.
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    print(f"Backup: {backup.name}")
    print(f"Added intents: {', '.join(NEW_INTENTS)}")
    print("Next: python train.py")


if __name__ == "__main__":
    main()

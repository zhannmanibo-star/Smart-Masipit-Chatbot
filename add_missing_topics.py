"""
Topics found missing in the November 30, 2026 scan:

  service_not_offered             cedula, blotter or complaints, business clearance:
                                  not part of SMART MASIPIT, go to the barangay hall
  document_cancel                 a request cannot be cancelled online
  document_pickup_representative  someone else claiming the document
  account_change_email            changing the account's email address
  admin_tools                     Backups, Staff Roles, Audit Log (administrator)

Cedula, blotter, complaint and barangay business permit examples move from
out_of_scope to service_not_offered, so those questions get a useful answer
instead of "I am not sure". Mayor's permit and NBI clearance stay out of scope.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_missing_topics.py
    python train.py
English answers are in english_responses.py, the administrator's answer in
staff_responses.py ("admin" area).
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

# From out_of_scope to service_not_offered.
MOVED_FROM_OUT_OF_SCOPE = [
    "Paano kumuha ng Cedula?",
    "Requirements para sa business permit",
    "Permit para sa sari-sari store",
    "Paano magpablotter?",
    "May reklamo ako sa barangay",
    "Kailangan ko ng permit para magbukas ng sari sari store",
    "Can I apply for a business operating permit here?",
    "Magkano ang business permit para sa bagong tindahan?",
]

NEW_INTENTS = {
    "service_not_offered": {
        "responses": [
            "Hindi pa kasama sa SMART MASIPIT ang cedula (community tax certificate), "
            "blotter o reklamo, at barangay business clearance o permit. Pumunta sa "
            "barangay hall para dito. Para sa oras ng opisina at lokasyon, itanong lang "
            "sa akin. Kung may tanong kayo para sa barangay staff, pindutin ang "
            "\"Itanong sa barangay staff\" sa ilalim ng sagot."
        ],
        "patterns": [
            "pwede ba kumuha ng cedula dito",
            "may cedula ba sa system",
            "community tax certificate",
            "saan nakakakuha ng sedula",
            "paano magpa blotter",
            "gusto kong mag blotter",
            "magpapablotter ako",
            "may kaso ako sa kapitbahay",
            "magrereklamo ako sa kapitbahay namin",
            "may away kami ng kapitbahay saan magrereklamo",
            "paano mag file ng reklamo sa barangay",
            "file a complaint against my neighbor",
            "how do i file a barangay complaint",
            "can i report my neighbor here",
            "barangay business clearance",
            "paano kumuha ng barangay clearance para sa negosyo",
            "business permit sa barangay",
            "permit para sa maliit na tindahan",
            "how do i get a business clearance from the barangay",
            "katarungang pambarangay",
            "lupon tagapamayapa",
            "paano mag patawag ng hearing sa barangay",
        ],
    },
    "document_cancel": {
        "responses": [
            "Hindi pa puwedeng i-cancel ang document request online. Makipag-ugnayan sa "
            "barangay office o gamitin ang \"Itanong sa barangay staff\"; kaya ng staff na "
            "isara ang request. Kung pickup time lang ang gusto ninyong alisin o palitan, "
            "buksan ang request sa My Document Requests at gamitin ang Change pickup time "
            "o Remove my pickup time. Kung mali ang na-request, puwede kayong mag-request "
            "ulit ng tamang dokumento."
        ],
        "patterns": [
            "paano i-cancel ang document request",
            "pwede bang i-cancel ang request",
            "cancel request",
            "i-cancel ko na lang ang clearance",
            "ayoko na ituloy ang request ko",
            "hindi ko na kailangan ang dokumento",
            "paano bawiin ang request",
            "wrong document na-request ko",
            "nagkamali ako ng pinili na dokumento",
            "paano burahin ang request ko",
            "pwede bang i-delete ang document request",
            "cancel my request",
            "how to withdraw a document request",
            "can i delete my request",
            "i requested the wrong certificate",
            "doble ang request ko paano tanggalin",
            "napindot ko ng dalawang beses ang submit",
            "paano i-undo ang request",
        ],
    },
    "document_pickup_representative": {
        "responses": [
            "Walang setting sa SMART MASIPIT para magtalaga ng ibang kukuha ng dokumento. "
            "Bago pumunta ang ibang tao, itanong muna sa barangay office (o sa \"Itanong sa "
            "barangay staff\") kung pinapayagan ito at ano ang kailangang dalhin, halimbawa "
            "authorization letter at ID. Hindi ko kayang kumpirmahin ang patakaran ng "
            "barangay para dito."
        ],
        "patterns": [
            "pwede bang iba ang kumuha ng dokumento ko",
            "pwede ba ipakuha ang clearance",
            "ipapakuha ko na lang sa asawa ko",
            "si nanay ang kukuha ng papel ko pwede ba",
            "hindi ako makakapunta pwede bang representative",
            "may representative ba sa pag claim",
            "authorization letter",
            "kailangan ba ng authorization letter",
            "sulat ng pahintulot para kumuha ng dokumento",
            "pwede bang ipa claim sa iba",
            "can my wife pick up my clearance",
            "can a family member claim my document",
            "do i need an authorization letter",
            "someone else will pick up my document",
            "proxy pickup",
            "anong dadalhin ng kukuha para sa akin",
            "pwede bang ang anak ko ang kumuha ng certificate",
            "pwede bang ibang miyembro ng pamilya ang mag claim",
        ],
    },
    "account_change_email": {
        "responses": [
            "Kung hindi pa verified ang email ninyo (nasa Verify your email page pa kayo), "
            "puwede itong palitan doon: pindutin ang \"Wrong email address? Change it\", "
            "ilagay ang tamang email, at padadalhan kayo ng bagong code. Kapag verified na "
            "ang account, hindi ninyo ito mapapalitan nang mag-isa; makipag-ugnayan sa "
            "barangay office o gamitin ang \"Itanong sa barangay staff\"."
        ],
        "patterns": [
            "paano palitan ang email",
            "change email",
            "palit email",
            "mali ang email ko",
            "maling email ang nailagay ko",
            "typo sa email ko",
            "bagong email na ang gamit ko",
            "hindi ko na nagagamit ang dating email ko",
            "paano i-update ang email address ko",
            "pwede bang ibang email ang gamitin",
            "change my email address",
            "i entered the wrong email",
            "my email is wrong",
            "update email on my account",
            "lumang email pa ang nasa account ko",
            "saan papalitan ang email sa profile",
        ],
    },
    "admin_tools": {
        "responses": [
            "Para sa barangay administrator lamang ang Backups, Staff Roles at Audit Log. "
            "Kung kailangan ninyo ng tulong sa account o access, makipag-ugnayan sa "
            "administrator ng barangay."
        ],
        "patterns": [
            "paano mag backup",
            "backup ng database",
            "saan ang backups",
            "paano mag back up now",
            "download backup",
            "paano i-restore ang backup",
            "paano magdagdag ng staff",
            "paano magbigay ng role",
            "assign role sa staff",
            "paano gawing treasurer ang user",
            "paano tanggalin ang role ng staff",
            "staff roles",
            "saan ang audit log",
            "sino ang gumawa ng pagbabago sa system",
            "listahan ng nag sign in",
            "failed sign ins",
            "reset 2fa ng staff",
            "nawalan ng phone ang secretary hindi maka 2fa",
            "how do i add a staff member",
            "how to make a backup",
            "where is the audit log",
            "how do i give someone the captain role",
            "sino ang mga nag sign in ngayong araw",
            "login history ng mga user",
            "paano mag assign ng role na secretary",
            "gawing kagawad ang account ng isang user",
            "ibigay ang health staff role",
            "i-reset ang 2fa ng isang staff",
            "nawala ang cellphone ng staff paano ang two factor niya",
            "staff lost phone reset two factor",
        ],
    },
}


# Existing topics that need a few more examples so the new ones do not pull
# their questions away.
EXTRA_PATTERNS = {
    "privacy_my_data": [
        "paano ma-download ang lahat ng data ko sa system",
        "kopya ng lahat ng personal na impormasyon ko",
    ],
    "treasury": [
        "sino ang may access sa pondo ng barangay",
        "sino ang nakakakita ng cashbook",
    ],
    "barangay_officials": [
        "magdagdag ng kagawad sa barangay officials",
        "ilagay ang pangalan ng bagong kagawad",
    ],
    "document_status": [
        "ilang request ang naghihintay pa ng review",
        "gaano karami ang pending na request",
    ],
    "account_two_factor": [
        "nawala ang phone ko paano ako makakapag sign in",
        "wala na akong authenticator app",
    ],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    for tag in NEW_INTENTS:
        if tag in by_tag:
            raise SystemExit(f"{tag} already exists; this script was already applied.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-missing-topics-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    moved = {p.casefold() for p in MOVED_FROM_OUT_OF_SCOPE}
    oos = by_tag["out_of_scope"]
    found = [p for p in oos["patterns"] if p.casefold() in moved]
    if len(found) != len(MOVED_FROM_OUT_OF_SCOPE):
        raise SystemExit("Some out_of_scope examples to move were not found.")
    oos["patterns"] = [p for p in oos["patterns"] if p.casefold() not in moved]

    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    for tag, patterns in EXTRA_PATTERNS.items():
        for pattern in patterns:
            key = pattern.casefold().strip()
            if key in seen:
                raise SystemExit(f"Example already used by another topic: {pattern}")
            seen.add(key)
            by_tag[tag]["patterns"].append(pattern)

    for tag, spec in NEW_INTENTS.items():
        patterns = list(found) if tag == "service_not_offered" else []
        for pattern in spec["patterns"]:
            key = pattern.casefold().strip()
            if key in seen:
                raise SystemExit(f"Example already used by another topic: {pattern}")
            seen.add(key)
            patterns.append(pattern)
        data["intents"].append({"tag": tag, "patterns": patterns, "responses": spec["responses"]})

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    print(f"Backup: {backup.name}")
    print(f"Moved {len(found)} examples from out_of_scope; added {len(NEW_INTENTS)} topics")
    print("Next: python train.py")


if __name__ == "__main__":
    main()

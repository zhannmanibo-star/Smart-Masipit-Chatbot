"""
Teaches the chatbot three more SMART MASIPIT topics (November 29, 2026):
"Itanong sa barangay staff" (passing a question on to barangay staff),
why the assistant is sometimes asleep or slow, and the barangay officials
(their names are shown below the answer by SMART MASIPIT).

It also updates two answers: ayuda (the household's recorded ayuda is now
shown below the answer) and "what can you do".

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_assistant_topics.py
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
    "ask_barangay_staff": {
        "responses": [
            "Kapag hindi ko masagot ang tanong mo, may lalabas na button na "
            "\"Itanong sa barangay staff\" sa ilalim ng sagot. Pindutin ito, ayusin "
            "ang tanong kung kailangan, at ipadala. Makikita ito ng barangay staff "
            "at sasagutin nila. Makakatanggap ka ng abiso (🔔, email, at phone "
            "notification kung naka-on), at makikita ang sagot sa Assistant page, "
            "sa \"Mga tanong mo sa barangay\". Hanggang 3 tanong ang pwedeng "
            "naghihintay nang sabay. Huwag isama ang password, ID number o detalye "
            "ng kalusugan. Para sa agarang tulong, pumunta o tumawag sa barangay office."
        ],
        "patterns": [
            "paano makausap ang barangay staff",
            "pwede ko bang makausap ang tao",
            "gusto ko makausap ang totoong tao",
            "may staff ba akong pwedeng tanungin",
            "paano magtanong sa secretary",
            "paano magpadala ng tanong sa barangay",
            "hindi mo masagot ang tanong ko sino pwedeng sumagot",
            "ipasa mo sa staff ang tanong ko",
            "pakipasa sa barangay ang tanong ko",
            "saan ko makikita ang sagot ng barangay sa tanong ko",
            "nasaan ang sagot sa tanong ko sa staff",
            "kailan sasagutin ng staff ang tanong ko",
            "ilang tanong ang pwede kong ipadala sa staff",
            "para saan ang itanong sa barangay staff",
            "ano ang itanong sa barangay staff na button",
            "may live agent ba",
            "pwede bang chat sa admin",
            "can i talk to a real person",
            "how do i ask barangay staff",
            "can you pass my question to the staff",
            "where do i see the answer from the barangay",
            "how many questions can i send to the staff",
            "is there a human agent",
            "talk to staff",
            "pa connect sa staff",
            "tanong ko po sa staff",
            # Staff
            "paano sagutin ang tanong ng residente",
            "saan makikita ang mga tanong ng residente",
            "paano isara ang tanong ng residente",
            "how do i answer resident questions",
            "where are the questions from residents",
        ],
    },
    "assistant_sleeping": {
        "responses": [
            "Kapag matagal walang gumagamit, natutulog ang assistant para makatipid. "
            "Makikita ito sa robot na nakapikit at may \"zzz\". Pagbukas ng chat, "
            "ginigising ito, at karaniwang handa na ito sa loob ng mga isang minuto. "
            "Kaya mabagal ang unang sagot, pero mabilis na ang mga kasunod. Kung "
            "lumabas ang \"hindi available\", maghintay sandali at subukan ulit."
        ],
        "patterns": [
            "bakit mabagal ang sagot mo",
            "ang tagal mo sumagot",
            "bakit natutulog ang assistant",
            "bakit may zzz ang robot",
            "bakit nakapikit ang robot",
            "tulog ka ba",
            "gising ka na ba",
            "bakit ginigising pa ang assistant",
            "ano ibig sabihin ng ginigising ang assistant",
            "bakit natagalan ang unang sagot",
            "bakit hindi available ang assistant",
            "bakit laging loading ang chatbot",
            "offline ba ang chatbot",
            "sira ba ang chatbot",
            "why are you so slow",
            "why is the assistant sleeping",
            "what does the zzz mean",
            "why does the first answer take long",
            "is the chatbot offline",
            "why is the assistant waking up",
            "bakit ang bagal ng chatbot",
            "natutulog po ba kayo",
        ],
    },
    "barangay_officials": {
        "responses": [
            "Ang mga opisyal ng Barangay Masipit ay ang Punong Barangay (Kapitan) at ang "
            "mga Kagawad (Sangguniang Barangay Members). Ang pangalan ng Punong Barangay "
            "ang nakalagay sa mga dokumentong inilalabas ng barangay, at isang Kagawad "
            "ang saksi sa Oath of Undertaking. Makikita sa ibaba ang kasalukuyang "
            "nakatala sa SMART MASIPIT, kung mayroon."
        ],
        "patterns": [
            "Sino ang kapitan ng Masipit?",
            "Sino-sino ang mga kagawad?",
            "sino ang kapitan ngayon",
            "sino ang punong barangay",
            "ano pangalan ng kapitan",
            "sino ang barangay captain",
            "sino ang mga konsehal ng barangay",
            "listahan ng mga kagawad",
            "sino ang mga opisyal ng barangay",
            "sino ang pumipirma sa clearance",
            "kaninong pangalan ang nasa dokumento",
            "sino ang nakapirma sa certificate",
            "sino ang sb members",
            "who is the barangay captain",
            "who are the councilors",
            "who are the barangay officials",
            "who signs the barangay clearance",
            "list of kagawad",
            "kapitan sino po",
            "officials ng masipit",
            # Staff
            "paano ilagay ang pangalan ng kapitan sa dokumento",
            "paano magdagdag ng kagawad",
            "saan babaguhin ang pangalan ng punong barangay",
            "walang captain account paano lalabas ang pangalan",
            "how do i add the kagawad names",
            "where do i set the punong barangay name",
        ],
    },
}


UPDATED_RESPONSES = {
    "aid_programs": (
        "Ang ayuda o relief distribution ay itinatala ng authorized barangay staff "
        "bawat household, batay sa resident registry. Walang online na pag-apply ng "
        "ayuda. Makikita sa ibaba ang naitalang ayuda ng inyong household, kung "
        "mayroon. Para sa schedule at kung sino ang kasama, makipag-ugnayan sa "
        "barangay office o abangan ang Announcements. Huwag ipadala sa chat ang "
        "personal o household details."
    ),
    "chatbot_capabilities": (
        "Gabay sa paggamit ng SMART MASIPIT ang maibibigay ko: accounts at "
        "verification, document requests at pickup time, walk-in services, resident "
        "registry, health modules, ayuda, events, announcements, at phone "
        "notifications. Ipinapakita sa ibaba ng sagot ang status ng sarili mong "
        "document request at ang naitalang ayuda ng inyong household. Kapag hindi ko "
        "masagot ang tanong, pwede mo itong ipasa sa barangay staff gamit ang "
        "\"Itanong sa barangay staff\". Hindi ko nakikita ang health records, at hindi "
        "ako nagsusumite, nag-eedit, o nag-aapprove ng records. Huwag ipadala dito ang "
        "password, code, valid ID, selfie, o clinical records."
    ),
}


# More examples for existing topics, so the new topics do not take them.
EXTRA_PATTERNS = {
    "privacy_my_data": [
        "how to close my account on smart masipit",
        "i would like to delete my account",
        "close account smart masipit",
    ],
    "ask_barangay_staff": [],
}


# Examples now answered by a new topic.
MOVED_PATTERNS = {
    "out_of_scope": ["Sino ang kapitan ng Masipit?", "Sino-sino ang mga kagawad?"],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}

    for tag in NEW_INTENTS:
        if tag in by_tag:
            raise SystemExit(f"{tag} already exists; this script was already applied.")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-assistant-topics-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    for tag, patterns in MOVED_PATTERNS.items():
        drop = {p.casefold() for p in patterns}
        by_tag[tag]["patterns"] = [p for p in by_tag[tag]["patterns"] if p.casefold() not in drop]

    for tag, response in UPDATED_RESPONSES.items():
        by_tag[tag]["responses"] = [response]

    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    for tag, patterns in EXTRA_PATTERNS.items():
        for pattern in patterns:
            key = pattern.casefold().strip()
            if key not in seen and tag in by_tag:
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

"""
Shorter, easier-to-scan answers (November 30, 2026).

Studies of site chatbots found that people want answers they can scan
quickly; a longer answer was not a better one. The 18 answers longer than
400 letters are written again: a short first line that answers, then
numbered steps or short lines. No information is removed.

Updates the Filipino answer in intents.json, the English answer in
english_responses.py, and responses.json (the same as train.py writes),
so no retraining is needed: the example questions do not change.

A backup of intents.json and english_responses.py is written first.
Run:
    python shorten_answers.py
"""

import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent

ANSWERS = {
    "privacy_my_data": (
        "Nasa My profile → Data privacy ang inyong mga karapatan sa ilalim ng Data Privacy Act.\n\n"
        "Download my data\n"
        "• File ng inyong account, resident record, household at document requests. Hihingin muna ang password.\n"
        "• Hindi kasama ang health records: humingi ng kopya sa Barangay Health Center.\n\n"
        "Close my account\n"
        "1. Pindutin ang Request to close my account.\n"
        "2. Ilagay ang password (at dahilan kung gusto), at ipadala.\n"
        "3. Ire-review ito ng barangay administrator. Puwede itong i-cancel habang pending.\n"
        "Kapag naaprubahan: hindi na makakapag-sign in, at buburahin ang email, password, profile photo at ID images. "
        "Mananatili sa barangay ang resident record, household, mga naibigay na dokumento at health records bilang opisyal na rekord.\n\n"
        "Ang ID photos at selfie ng account application ay kusang binubura 6 na buwan matapos itong maaprubahan o ma-reject.",
        "Your rights under the Data Privacy Act are in My profile → Data privacy.\n\n"
        "Download my data\n"
        "• A file with your account, resident record, household and document requests. You are asked for your password first.\n"
        "• Health records are not included: ask the Barangay Health Center for a copy.\n\n"
        "Close my account\n"
        "1. Press Request to close my account.\n"
        "2. Enter your password (and a reason if you like), and send it.\n"
        "3. The barangay administrator reviews it. You can cancel it while it is pending.\n"
        "Once approved: you can no longer sign in, and your email, password, profile photo and ID images are removed. "
        "Your resident record, household, issued documents and health records stay with the barangay as official records.\n\n"
        "The ID photos and selfie from your account application are deleted automatically 6 months after it is approved or rejected.",
    ),
    "notifications": (
        "May tatlong paraan ng abiso: ang 🔔 sa itaas ng page, email, at phone notification (push).\n\n"
        "Para i-on ang phone notification:\n"
        "1. Buksan ang My profile → Phone notifications.\n"
        "2. Pindutin ang Turn on, at piliin ang Allow kapag nagtanong ang browser.\n"
        "3. Gawin ito sa bawat phone na ginagamit.\n"
        "Sa iPhone: pindutin muna ang Share → \"Add to Home Screen\", tapos buksan ang SMART MASIPIT mula sa Home Screen.\n\n"
        "May abiso kapag ready na o hindi naaprubahan ang dokumento, kapag may emergency announcement ang barangay, "
        "at paalala mga isang araw bago ang piniling pickup time (7 AM hanggang 8 PM lang ipinapadala).\n\n"
        "Kung walang dumarating: tingnan kung naka-block ang notifications sa browser settings, at ang Spam folder ng email.",
        "Notices come three ways: the 🔔 at the top of the page, email, and phone notifications (push).\n\n"
        "To turn on phone notifications:\n"
        "1. Open My profile → Phone notifications.\n"
        "2. Press Turn on, and choose Allow when the browser asks.\n"
        "3. Do this on each phone you use.\n"
        "On iPhone: first tap Share → \"Add to Home Screen\", then open SMART MASIPIT from the Home Screen.\n\n"
        "You get a notice when your document is ready or not approved, when the barangay posts an emergency announcement, "
        "and a reminder about a day before your chosen pickup time (sent only between 7 AM and 8 PM).\n\n"
        "If nothing arrives: check whether notifications are blocked in your browser settings, and your email's Spam folder.",
    ),
    "chatbot_capabilities": (
        "Gabay ako sa paggamit ng SMART MASIPIT: accounts at verification, document requests at pickup time, "
        "walk-in services, resident registry, health modules, ayuda, events, announcements, at phone notifications.\n\n"
        "• Sa ibaba ng sagot, makikita ang status ng sarili mong document request at ang naitalang ayuda ng inyong household.\n"
        "• Kapag hindi ko masagot, puwede mong ipasa ang tanong gamit ang \"Itanong sa barangay staff\".\n"
        "• Hindi ko nakikita ang health records, at hindi ako nagsusumite, nag-eedit o nag-aapprove ng records.\n\n"
        "Huwag ipadala dito ang password, code, valid ID, selfie o clinical records.",
        "I guide you in using SMART MASIPIT: accounts and verification, document requests and pickup times, "
        "walk-in services, the resident registry, health modules, ayuda, events, announcements, and phone notifications.\n\n"
        "• Below the answer you see the status of your own document requests and the ayuda recorded for your household.\n"
        "• If I cannot answer, you can pass the question on with \"Ask barangay staff\".\n"
        "• I cannot see health records, and I do not submit, edit or approve records.\n\n"
        "Do not send passwords, codes, valid IDs, selfies or clinical records here.",
    ),
    "account_two_factor": (
        "Required ang two-factor sign-in sa staff accounts; password lang ang gamit ng resident accounts.\n\n"
        "Pag-set up (My profile → Two-factor sign-in):\n"
        "1. I-scan ang QR gamit ang authenticator app (halimbawa Google o Microsoft Authenticator).\n"
        "2. Ilagay ang code mula sa app.\n"
        "3. Itabi ang recovery codes.\n\n"
        "Sa pag-sign in, ilagay ang 6-digit code mula sa app. I-check ang Remember this device for 30 days sa sariling device lang; "
        "magagamit ang Forget all devices sa My profile.\n\n"
        "Nawala ang phone? Gumamit ng recovery code; kung wala, makipag-ugnayan sa administrator. "
        "Huwag ibigay ang code o recovery codes sa chatbot.",
        "Two-factor sign-in is required for staff accounts; resident accounts sign in with a password only.\n\n"
        "To set it up (My profile → Two-factor sign-in):\n"
        "1. Scan the QR code with an authenticator app (for example Google or Microsoft Authenticator).\n"
        "2. Enter the code from the app.\n"
        "3. Keep the recovery codes safe.\n\n"
        "When signing in, enter the 6-digit code from the app. Tick Remember this device for 30 days only on your own device; "
        "Forget all devices in My profile undoes it.\n\n"
        "Lost your phone? Use a recovery code; if you have none, contact the administrator. "
        "Never share codes or recovery codes with the chatbot.",
    ),
    "account_identity_verification": (
        "Sa identity verification form, kunan ang harap at likod ng valid ID at ang inyong selfie.\n\n"
        "1. Payagan ang camera sa browser. Kung na-block, payagan ito sa site permissions at buksan ulit ang capture step.\n"
        "2. Sa selfie, hawakan ang valid ID at sundin ang random na instruction sa screen (halimbawa ilang daliri ang itataas). "
        "Patunay ito na kayo mismo ang nasa larawan at hindi lumang litrato.\n"
        "3. Kung malabo ang larawan, gamitin ang Retake bago isumite.\n\n"
        "Secretary o Captain ang magre-review. Sa verification form lamang isumite ang mga larawan, hindi sa chatbot.",
        "Use the identity verification form to capture the front and back of your valid ID and your selfie.\n\n"
        "1. Allow camera access in your browser. If it is blocked, allow it in the site permissions and reopen the capture step.\n"
        "2. In the selfie, hold your valid ID and follow the random instruction on screen (such as how many fingers to raise). "
        "It proves the person in the photo is you, not an old picture.\n"
        "3. If a photo is blurry, use Retake before submitting.\n\n"
        "The Secretary or Captain reviews it. Submit photos only through the verification form, not through this chatbot.",
    ),
    "account_login_locked": (
        "Pansamantalang hinaharang ang pag-sign in kapag maraming maling password, para hindi mahulaan ng iba ang account.\n\n"
        "• 5 maling subok sa loob ng isang minuto: maghintay ng isang minuto.\n"
        "• 10 maling subok sa loob ng 15 minuto: maghintay ng hanggang 15 minuto.\n"
        "• Makikita sa login page kung ilang segundo pa bago makasubok ulit.\n\n"
        "Kusang natatanggal ang harang; hindi ito kailangang ipa-unlock sa barangay. "
        "Kung hindi na maalala ang password, gamitin ang Forgot your password sa halip na manghula. Huwag ibigay ang password sa chat.",
        "Sign-in is blocked for a short time after many wrong passwords, so no one can guess their way into an account.\n\n"
        "• 5 wrong tries within a minute: wait one minute.\n"
        "• 10 wrong tries within 15 minutes: wait up to 15 minutes.\n"
        "• The login page shows how many seconds are left before you can try again.\n\n"
        "The block ends by itself; the barangay does not need to unlock it. "
        "If you do not remember your password, use Forgot your password instead of guessing. Do not share your password in the chat.",
    ),
    "ask_barangay_staff": (
        "Kapag hindi ko masagot ang tanong mo, may button na \"Itanong sa barangay staff\" sa ilalim ng sagot.\n\n"
        "1. Pindutin ito, ayusin ang tanong kung kailangan, at ipadala.\n"
        "2. Makikita at sasagutin ito ng barangay staff.\n"
        "3. May abiso ka (🔔, email, at phone notification kung naka-on), at nasa Assistant page ang sagot, sa \"Mga tanong mo sa barangay\".\n\n"
        "Hanggang 3 tanong ang puwedeng naghihintay nang sabay. Huwag isama ang password, ID number o detalye ng kalusugan. "
        "Para sa agarang tulong, pumunta o tumawag sa barangay office.",
        "When I cannot answer your question, an \"Ask barangay staff\" button appears under the answer.\n\n"
        "1. Press it, edit the question if needed, and send it.\n"
        "2. Barangay staff will see it and answer.\n"
        "3. You get a notice (🔔, email, and a phone notification if turned on), and the answer is on the Assistant page under \"Mga tanong mo sa barangay\".\n\n"
        "Up to 3 questions can wait at a time. Do not include passwords, ID numbers or health details. "
        "For urgent help, visit or call the barangay office.",
    ),
    "document_pickup_time": (
        "Puwedeng pumili ng oras ng pagkuha kapag Ready for release na ang request.\n\n"
        "1. Buksan ang request sa My Document Requests.\n"
        "2. Sa Pickup time, pumili ng petsa at oras mula sa mga bakanteng slot, tapos Save pickup time.\n"
        "3. Para palitan o alisin: Change pickup time o Remove my pickup time.\n\n"
        "Sumusunod ang slots sa office days at oras ng barangay, may limitadong tao bawat slot, at walang slot sa araw na sarado ang tanggapan. "
        "Kung walang angkop na oras, makipag-ugnayan sa barangay office.",
        "You can choose a pickup time once the request is Ready for release.\n\n"
        "1. Open the request in My Document Requests.\n"
        "2. Under Pickup time, choose a date and time from the open slots, then Save pickup time.\n"
        "3. To change or remove it: Change pickup time or Remove my pickup time.\n\n"
        "Slots follow the barangay's office days and hours, each slot takes a limited number of people, and there are no slots on days the office is closed. "
        "If no time fits, contact the barangay office.",
    ),
    "system_overview": (
        "Ang SMART MASIPIT ay web-based information system para sa Barangay Masipit. Sakop nito ang:\n\n"
        "• resident registry at household records\n"
        "• resident account registration at verification\n"
        "• document requests na may pickup time at QR code\n"
        "• health records: consultations, blood pressure, immunization, health history at maternal records\n"
        "• announcements at events calendar\n\n"
        "Magkakaiba ang access ng residents at authorized staff ayon sa kanilang role.",
        "SMART MASIPIT is a web-based information system for Barangay Masipit. It covers:\n\n"
        "• the resident registry and household records\n"
        "• resident account registration and verification\n"
        "• document requests with pickup times and QR codes\n"
        "• health records: consultations, blood pressure, immunization, health history and maternal records\n"
        "• announcements and an events calendar\n\n"
        "Residents and authorized staff have different access according to their role.",
    ),
    "document_pickup": (
        "Hintayin ang Ready for release; ang Approved ay hindi pa nangangahulugang puwede nang kunin.\n\n"
        "• Kapag handa na, may pickup notice sa inyong request at sa email ng eligible na account.\n"
        "• Puwede ring pumili ng pickup time sa request page.\n"
        "• Sa barangay office: magdala ng isang valid ID at ipakita ang QR code o reference number (Show QR sa My Document Requests).\n\n"
        "Kung may bukas kang request, makikita sa ibaba ang status at pickup time nito.",
        "Wait for Ready for release; Approved does not yet mean the document can be picked up.\n\n"
        "• When it is ready, a pickup notice appears on your request and is emailed to the eligible account.\n"
        "• You can also choose a pickup time on the request page.\n"
        "• At the barangay office: bring one valid ID and show the QR code or reference number (Show QR in My Document Requests).\n\n"
        "If you have an open request, its status and pickup time are shown below.",
    ),
    "greeting": (
        "Magandang araw! Ako ang SMART MASIPIT Virtual Assistant.\n\n"
        "Makakatulong ako sa account registration at verification, document requests at pickup time, walk-in services, "
        "resident registry, health records, events, announcements, at lokasyon ng barangay hall.\n\n"
        "Gabay sa paggamit ng system ang maibibigay ko. Hindi ko nakikita ang health records at ibang personal records, "
        "pero ipinapakita sa ibaba ng sagot ang status ng sarili mong document request.",
        "Good day! I am the SMART MASIPIT Virtual Assistant.\n\n"
        "I can help with account registration and verification, document requests and pickup times, walk-in services, "
        "the resident registry, health records, events, announcements, and the barangay hall location.\n\n"
        "I give guidance on using the system. I cannot see health records or other personal records, "
        "but the status of your own document requests is shown below the answer.",
    ),
    "document_for_dependent": (
        "Puwedeng mag-request ang naka-link na magulang o guardian para sa batang wala pang 18 na walang sariling account.\n\n"
        "1. Ang barangay staff ang nag-uugnay ng magulang o guardian sa record ng bata.\n"
        "2. Kapag naka-link na, piliin ang pangalan ng bata sa Request a document.\n"
        "3. Lalabas ito sa inyong My Document Requests na may tatak na para sa bata.\n\n"
        "Kapag 13 taong gulang na ang bata, puwede na siyang gumawa ng sariling account.",
        "A linked parent or guardian can request documents for a child under 18 who has no account of their own.\n\n"
        "1. Barangay staff link the parent or guardian to the child's record.\n"
        "2. Once linked, choose the child's name in Request a document.\n"
        "3. The request appears in your My Document Requests marked as being for the child.\n\n"
        "When the child turns 13, they may create their own account.",
    ),
    "app_install": (
        "Puwedeng i-install ang SMART MASIPIT sa phone o computer na parang app; wala itong hiwalay na app sa Play Store o App Store.\n\n"
        "• Chrome o Edge: pindutin ang Install app (o I-install ang app sa landing page) kapag lumabas, "
        "o sa menu ng browser piliin ang Install app o Add to Home screen.\n"
        "• iPhone: buksan sa Safari → Share → Add to Home Screen.\n\n"
        "Pareho pa rin ang account at mga feature.",
        "You can install SMART MASIPIT on your phone or computer like an app; there is no separate app in the Play Store or App Store.\n\n"
        "• Chrome or Edge: press Install app (or I-install ang app on the landing page) when it appears, "
        "or in the browser menu choose Install app or Add to Home screen.\n"
        "• iPhone: open it in Safari → Share → Add to Home Screen.\n\n"
        "Your account and features stay the same.",
    ),
    "treasury": (
        "Ang Barangay Treasurer ang nagtatala sa Cashbook ng koleksyon (perang natanggap) at disbursement (perang ginastos) ng barangay, "
        "kasama ang Official Receipt (OR) number.\n\n"
        "• Ang Treasurer, ang Punong Barangay at ang administrator lang ang nakakakita nito; hindi ito bahagi ng resident account.\n"
        "• Para sa bayad ng dokumento, kumpirmahin sa barangay office ang halaga at humingi ng Official Receipt.",
        "The Barangay Treasurer records the barangay's collections (money received) and disbursements (money paid out) in the Cashbook, "
        "with the Official Receipt (OR) number.\n\n"
        "• Only the Treasurer, the Punong Barangay and the administrator can see it; it is not part of a resident account.\n"
        "• For document fees, confirm the amount at the barangay office and ask for an Official Receipt.",
    ),
    "health_blood_pressure": (
        "Authorized health staff ang nag-eencode ng blood pressure sa consultation form.\n\n"
        "• Magkahiwalay ang systolic at diastolic fields, sa mmHg. Ilagay ang parehong values.\n"
        "• Kung hindi nasukat, iwanang blanko ang dalawa; huwag mag-imbento ng reading.\n\n"
        "Para sa interpretasyon ng resulta, makipag-ugnayan sa health professional. Hindi nagbibigay ng clinical interpretation ang chatbot.",
        "Authorized health staff record blood pressure in the consultation form.\n\n"
        "• Systolic and diastolic have separate fields, in mmHg. Enter both values.\n"
        "• If it was not measured, leave both blank; do not invent a reading.\n\n"
        "Contact a health professional for interpretation of the result. The chatbot does not provide clinical interpretations.",
    ),
    "document_qr_code": (
        "May sariling QR code ang bawat bukas na document request.\n\n"
        "1. Buksan ang My Document Requests at pindutin ang Show QR (puwede ring i-save gamit ang Save image).\n"
        "2. Ipakita ito sa barangay office; i-scan ito ng staff para mabuksan agad ang inyong request.\n\n"
        "May personal na barangay QR din sa My profile. Dalhin pa rin ang valid ID sa pagkuha ng dokumento, at huwag i-post online ang inyong QR.",
        "Every open document request has its own QR code.\n\n"
        "1. Open My Document Requests and select Show QR (you can also keep it with Save image).\n"
        "2. Show it at the barangay office; staff scan it to open your request right away.\n\n"
        "There is also a personal barangay QR on My profile. Still bring a valid ID when you pick up the document, and do not post your QR online.",
    ),
    "document_cancel": (
        "Hindi pa puwedeng i-cancel ang document request online.\n\n"
        "• Makipag-ugnayan sa barangay office o gamitin ang \"Itanong sa barangay staff\"; kaya ng staff na isara ang request.\n"
        "• Pickup time lang ang aalisin o papalitan? Buksan ang request sa My Document Requests → Change pickup time o Remove my pickup time.\n"
        "• Mali ang na-request? Puwede kayong mag-request ulit ng tamang dokumento.",
        "A document request cannot be cancelled online yet.\n\n"
        "• Contact the barangay office or use \"Ask barangay staff\"; staff can close the request.\n"
        "• Only the pickup time? Open the request in My Document Requests → Change pickup time or Remove my pickup time.\n"
        "• Requested the wrong document? You can request the right one.",
    ),
    "account_password_reset": (
        "Sa login page, piliin ang Forgot your password.\n\n"
        "1. Ilagay ang registered email. Magpapadala ng 6-digit code (tingnan din ang Spam folder).\n"
        "2. Ilagay ang code at ang bagong password: hindi bababa sa 12 characters, may letra at numero.\n\n"
        "Valid ang code nang 15 minuto. Puwedeng humingi ng bago pagkalipas ng isang minuto, hanggang 5 code bawat araw. "
        "Huwag ibigay ang code o password sa chatbot.",
        "On the login page, choose Forgot your password.\n\n"
        "1. Enter your registered email. A 6-digit code is sent (check the Spam folder too).\n"
        "2. Enter the code and your new password: at least 12 characters, with letters and numbers.\n\n"
        "The code works for 15 minutes. You can ask for a new one after a minute, up to 5 codes a day. "
        "Never give the code or your password to the chatbot.",
    ),
}


def py_string(text: str, indent: str = "        ") -> str:
    """A Python string literal for english_responses.py, one line per sentence group."""
    parts = re.split(r"(?<=\n)", text)
    lines = [indent + json.dumps(part, ensure_ascii=False) for part in parts if part]
    return "(\n" + "\n".join(lines) + "\n    )"


def main():
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")

    intents_path = BASE / "intents.json"
    english_path = BASE / "english_responses.py"
    (BASE / f"intents.before-short-answers-{stamp}.json").write_bytes(intents_path.read_bytes())
    (BASE / f"english_responses.before-short-answers-{stamp}.py").write_bytes(english_path.read_bytes())

    data = json.loads(intents_path.read_text(encoding="utf-8-sig"))
    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    for tag, (fil, _) in ANSWERS.items():
        by_tag[tag]["responses"] = [fil]
    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    intents_path.write_bytes(text.encode("utf-8"))

    # responses.json is written the same way as train.py writes it.
    responses_path = BASE / "responses.json"
    responses = json.loads(responses_path.read_text(encoding="utf-8-sig"))
    for tag, (fil, _) in ANSWERS.items():
        responses[tag] = [fil]
    body = json.dumps(responses, ensure_ascii=False, indent=2) + "\n"
    responses_path.write_bytes(body.replace("\n", "\r\n").encode("utf-8"))

    source = english_path.read_bytes().decode("utf-8")
    crlf = "\r\n" in source
    source = source.replace("\r\n", "\n")
    for tag, (_, en) in ANSWERS.items():
        pattern = re.compile(r'(\n    "' + re.escape(tag) + r'": )\((?:\n        [^\n]*)+\n    \),')
        if len(pattern.findall(source)) != 1:
            raise SystemExit(f"English answer for {tag} not found once.")
        source = pattern.sub(lambda m: m.group(1) + py_string(en) + ",", source)
    if crlf:
        source = source.replace("\n", "\r\n")
    english_path.write_bytes(source.encode("utf-8"))

    print(f"Shortened {len(ANSWERS)} answers (Filipino and English). Backups: *.before-short-answers-{stamp}.*")


if __name__ == "__main__":
    main()

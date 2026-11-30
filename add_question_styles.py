"""
More ways people actually type their questions (November 30, 2026).

Studies of chatbot logs show most real questions are short: single words or
keywords, often without a question mark, with typos and text-speak. Filipino
users also mix English and Tagalog, drop affixes and use shortcuts such as
pano, san, bat, ung, kc, nlng, aq, cno and d2.

So each topic gets a few examples in these styles: keyword only, text-speak,
no punctuation, typos, Taglish without affixes, polite "po", and statements
("hindi ko makita ang request ko") instead of questions. The new test
questions were written first and are not copied here.

A backup of intents.json is written first, like the other expand scripts.
Run, then retrain:
    python add_question_styles.py
    python train.py
"""

import json
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
INTENTS = BASE / "intents.json"

EXAMPLES = {
    "greeting": ["hi admin", "gud pm po", "good evening po admin"],
    "goodbye": ["ty po", "salamat ng marami", "thank u", "ok salamat", "sge salamat po"],
    "document_list": ["anong papel pwede i request", "list ng documents", "anu mga certificate meron",
                      "mga dokumento na kaya i-request online"],
    "document_clearance": ["brgy clearance", "barangay clearance pano", "need ko clearance pra sa trabaho",
                           "clearance pra sa employment", "pa request ng clearance po", "clearnce requirements",
                           "kukuha aq ng brgy clearance"],
    "document_indigency": ["indigency certificate", "certificate of indigency pano", "indigent cert para sa hospital",
                           "pa request indigency po", "indigncy", "need indigency pra sa medical assistance"],
    "document_additional_types": ["good moral", "certificate of residency pano", "cert of residency",
                                  "occupancy permit", "first time jobseeker", "closure cert",
                                  "oath of undertaking pano"],
    "document_request_process": ["approve request", "pano mag approve ng request", "start review",
                                 "tanggihan ang request", "reject ng document request", "mark as ready for release"],
    "document_status": ["request status", "status ng papel ko", "nasan na request ko",
                        "di ko mahanap ang request ko", "ano na nangyari sa request ko",
                        "under review pa rin ang request ko", "ilan ang pending na request"],
    "document_pickup": ["pwede na b kunin", "ready for release na", "kelan pwede kunin ang papel",
                        "released na b ang clearance ko", "pickup ng dokumento", "record release"],
    "document_pickup_time": ["pickup schedule", "pumili ng pickup time", "oras ng pagkuha",
                             "change pickup time", "time slot pickup", "pickup slots", "pumili ng araw kung kailan kukunin ang dokumento", "san pipiliin ang petsa ng pagkuha"],
    "document_qr_code": ["qr", "show qr", "san ang qr ko", "scan qr code ng request",
                         "qr code ng request ko", "di ma scan ang qr"],
    "document_walk_in": ["walk in request", "walang account pde b pumunta na lang",
                         "walk-in sa brgy hall", "pumunta na lang sa barangay hall para mag request",
                         "encode walk in"],
    "document_for_dependent": ["request para sa anak", "para sa anak ko", "clearance ng anak ko na 16",
                               "dependent request", "anak ko menor de edad pano request"],
    "document_cancel": ["i cancel ko na po ung request", "cancel ko na lang papel ko", "di ko na kailangan ung request",
                        "pano icancel", "cancel ng document request", "wrong request pa cancel"],
    "document_pickup_representative": ["representative", "pakuha sa iba", "ipapa claim ko sa asawa ko",
                                       "authorization letter pra sa pag kuha", "iba ang kukuha ng papel",
                                       "pwede b iba mag claim"],
    "payment_info": ["fee", "magkano", "magkano clearance", "may bayad b", "gcash", "price ng indigency",
                     "bayad sa certificate", "how much is a barangay certificate", "how much does indigency cost", "price of good moral certificate"],
    "account_access": ["sign up", "create account", "register", "pano gumawa ng acc", "d makapag log in",
                       "log in problem", "di ako maka sign in"],
    "account_pending": ["pending account", "pending pa rin acc ko", "kelan maaaprove acc ko",
                        "account status", "verified na b ako", "approve account ng resident"],
    "account_identity_verification": ["valid id", "anong valid id", "selfie verification", "upload id",
                                      "id at selfie", "malabo id ng applicant"],
    "account_password_reset": ["reset password", "nakalimutan q pw", "forgot pass", "di ko maalala password",
                               "walang dumating na reset code", "reset pw"],
    "account_login_locked": ["locked out", "naka lock acc ko", "too many attempts", "try again in seconds",
                             "na block ako sa login"],
    "account_two_factor": ["two factor", "6 digit code", "authenticator", "recovery codes", "nawala phone ko 2fa"],
    "account_profile_settings": ["my profile", "profile picture", "palit profile pic", "upload photo profile",
                                 "edit profile"],
    "account_minimum_age": ["age requirement", "ilang taon pwede gumamit", "minor pwede b mag register",
                            "15 years old pwede b", "edad para makapag register"],
    "account_change_email": ["change email address", "maling email", "typo sa email", "email ko mali",
                             "palitan email ko po"],
    "census_registration": ["resident registration", "pa register sa barangay", "add new resident",
                            "encode resident", "bagong residente d2", "register resident record"],
    "census_requirements": ["census requirements", "ano kailangan sa census", "census info needed",
                            "ano itatanong sa census", "requirements para sa resident registration", "anong info hihingin pag nagpa register"],
    "census_household_update": ["household", "lumipat ng bahay", "update household", "transfer member",
                                "palit household head", "bagong member sa bahay"],
    "census_duplicate_check": ["duplicate", "doble record", "dalawa record ko", "duplicate resident",
                               "may kapangalan sa record"],
    "census_summary": ["population", "ilan residente", "report", "statistics", "bilang ng residente",
                       "demographics"],
    "census_not_official": ["psa census", "official census b to", "national census"],
    "census_sitio": ["sitio", "anong sitio", "list ng sitio", "sitio namin wala sa list", "purok"],
    "aid_programs": ["relief", "may relief b", "ayuda program", "nabigyan ng ayuda", "listahan ng ayuda",
                     "ayuda sa household namin"],
    "treasury": ["cashbook entry", "koleksyon", "disbursement", "void entry", "financial report",
                 "pondo ng brgy"],
    "witnessed_documents": ["witnessed", "oath na sinaksihan ko", "witness ng oath", "sinaksihan"],
    "barangay_events": ["event", "calendar", "activities ng barangay", "may activity b", "kalendaryo",
                        "clean up drive kelan"],
    "barangay_announcements": ["anunsyo", "news", "advisory", "bagong announcement", "abiso ng barangay"],
    "barangay_location": ["location", "address brgy hall", "san ang barangay", "map", "pano pumunta brgy hall"],
    "barangay_operating_hours": ["office hrs", "oras", "bukas b ngaun", "open b kayo", "sarado b sa linggo",
                                "anong oras open"],
    "barangay_officials": ["kapitan", "kagawad", "officials", "sino captain", "sk chairman", "secretary ng brgy"],
    "health_patient_record": ["patient record", "health record ko", "patient registration", "patient registry",
                              "record sa health center"],
    "health_consultation_history": ["consultation", "checkup history", "konsulta", "medical history ko"],
    "health_immunization_record": ["bakuna", "immunization", "vaccine record", "bakuna ng anak ko",
                                   "vaccination ng baby"],
    "health_center_schedule": ["health center open hrs", "bakunahan schedule", "checkup schedule",
                               "kelan bakunahan", "may doctor b"],
    "health_privacy_access": ["sino nakakakita health record", "privacy ng health record", "access log",
                              "sino nag open ng record ko", "access history"],
    "health_no_advice": ["masakit ulo ko", "anong gamot", "may lagnat anak ko anong gagawin", "ubo at sipon gamot",
                         "medical advice"],
    "health_maternal": ["prenatal", "buntis", "maternal record", "pregnancy record", "antepartum", "checkup ng buntis"],
    "health_blood_pressure": ["bp", "blood pressure", "bp record", "high blood ba to", "systolic diastolic"],
    "data_privacy": ["privacy", "privacy policy", "ligtas b data ko", "data privacy act", "secure b personal info"],
    "privacy_my_data": ["download data ko", "delete account", "close account", "burahin data ko", "copy ng data ko", "gaano katagal itatago ang id photo ko", "ilang buwan bago burahin ang id picture"],
    "notifications": ["notification", "notifs", "push notif", "walang notif", "bell", "email notif"],
    "app_install": ["app", "download app", "add to home screen", "install sa phone", "may apk b"],
    "chatbot_capabilities": ["ano kaya mo", "ano pwede itanong", "help", "pano ka gamitin", "anong alam mo",
                             "what can u do"],
    "system_overview": ["smart masipit", "ano to", "para san tong website", "about system", "ano ang system na ito"],
    "ask_barangay_staff": ["makausap staff", "tao kausap ko", "real person", "itanong sa staff",
                           "gusto ko kausap tao"],
    "assistant_sleeping": ["tulog bot", "zzz", "ang bagal mo", "loading lang", "bat ang tagal ng sagot"],
    "service_not_offered": ["blotter", "reklamo", "business permit", "sedula", "complaint sa kapitbahay",
                            "magrereklamo aq"],
    # Short questions that are not about the barangay system, so the shorter
    # examples above do not make the assistant answer everything.
    "out_of_scope": ["ml rank", "recipe adobo", "lyrics ng kanta", "joke nga", "weather",
                     "horoscope ko", "pa load", "crush ko", "math homework", "translate mo to",
                     "lotto result", "basketball score", "movie suggestion", "tiktok", "kanta",
                     "games", "bitcoin price", "love advice"],
    "admin_tools": ["backups", "roles", "audit", "staff role", "reset 2fa staff", "restore backup"],
}


def main():
    with INTENTS.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    by_tag = {intent["tag"]: intent for intent in data["intents"]}
    seen = {p.casefold().strip() for intent in data["intents"] for p in intent["patterns"]}

    unknown = [tag for tag in EXAMPLES if tag not in by_tag]
    if unknown:
        raise SystemExit(f"Unknown topics: {unknown}")

    duplicates = [p for patterns in EXAMPLES.values() for p in patterns if p.casefold().strip() in seen]
    if duplicates:
        raise SystemExit(f"Already used (or already applied): {duplicates}")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = BASE / f"intents.before-question-styles-{stamp}.json"
    backup.write_bytes(INTENTS.read_bytes())

    added = 0
    for tag, patterns in EXAMPLES.items():
        for pattern in patterns:
            key = pattern.casefold().strip()
            if key in seen:
                raise SystemExit(f"Repeated in this script: {pattern}")
            seen.add(key)
            by_tag[tag]["patterns"].append(pattern)
            added += 1

    text = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\r\n") + "\r\n"
    INTENTS.write_bytes(text.encode("utf-8"))

    print(f"Backup: {backup.name}")
    print(f"Added {added} examples to {len(EXAMPLES)} topics")
    print("Next: python train.py")


if __name__ == "__main__":
    main()

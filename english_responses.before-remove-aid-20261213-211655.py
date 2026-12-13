# This file is independent of train.py.
# Keep these translations updated when system behavior changes.

ENGLISH_RESPONSES = {
    "greeting": (
        "Good day! I am the SMART MASIPIT Virtual Assistant.\n"
        "\n"
        "I can help with account registration and verification, document requests and pickup times, walk-in services, the resident registry, health records, events, announcements, and the barangay hall location.\n"
        "\n"
        "I give guidance on using the system. I cannot see health records or other personal records, but the status of your own document requests is shown below the answer."
    ),

    "goodbye": (
        "Thank you! You can ask again if you have other questions "
        "about SMART MASIPIT."
    ),

    "document_list": (
        "SMART MASIPIT supports Barangay Clearance, Certificate of "
        "Indigency, Certificate of Residency, Oath of Undertaking, "
        "First-Time Jobseeker Barangay Certification, Certificate of "
        "Closure, Certificate of Good Moral, and Barangay Occupancy "
        "Permit. Select the appropriate document in the request form. "
        "Each request is subject to verification and barangay review."
    ),

    "document_clearance": (
        "To request a Barangay Clearance, sign in using an approved "
        "resident account, open document requests, select Barangay "
        "Clearance, and complete the required fields. You may also "
        "ask authorized staff to encode a walk-in request at the "
        "barangay hall. Confirm the requirements and any applicable "
        "fees with the barangay office."
    ),

    "document_indigency": (
        "Select Certificate of Indigency in the document request form "
        "and provide your purpose. Authorized barangay personnel will "
        "review eligibility and supporting information before approval. "
        "Contact the barangay office to confirm the requirements "
        "and any applicable fees."
    ),

    "document_request_process": (
        "Submit online with an approved resident account, or ask staff to encode a walk-in request at the barangay hall.\n"
        "\n"
        "1. Choose the document, how many copies, and the purpose. The fee is shown before you submit.\n"
        "2. The barangay reviews it and approves or rejects it.\n"
        "3. Once Approved, pay at the barangay hall if there is a fee; staff prepare the document.\n"
        "4. Wait for Ready for release, choose a pickup time, and bring a valid ID.\n"
        "\n"
        "One open request per document. For another copy of a released document, use Request another copy."
    ),

    "document_status": (
        "Open My Document Requests to view your actual request status: Submitted, Under review, Approved, Rejected, Ready for release, Released, Cancelled, or Closed — Not released. Approved means the request is approved for document preparation (and it is time to pay if there is a fee); it does not yet mean the document is ready for pickup. When you are signed in as a resident, your open requests are shown below this answer."
    ),

    "service_not_offered": (
        "SMART MASIPIT does not include the cedula (community tax "
        "certificate), blotter or complaints, or the barangay business "
        "clearance or permit yet. Please go to the barangay hall for these. "
        "Ask me for the office hours and location. For a question for the "
        "barangay staff, press \"Ask barangay staff\" below the answer."
    ),

    "document_cancel": (
        "You can cancel a request while it is still Submitted or Under review.\n"
        "\n"
        "1. Open the request in My Document Requests.\n"
        "2. Press Cancel this request and confirm.\n"
        "\n"
        "• Once it is Approved, it can no longer be cancelled online; contact the barangay office or use \"Ask barangay staff\".\n"
        "• Only the pickup time? Use Change pickup time or Remove my pickup time on the same page.\n"
        "• You can file a new request anytime."
    ),

    "document_copies": (
        "You can ask for more than one copy in one request.\n"
        "\n"
        "• On the request form, enter the number under Number of copies (1 if you need one). The barangay sets a limit; for more, request at the barangay hall.\n"
        "• The fee is per copy, for example ₱50 × 3 = ₱150. The total is shown before you submit.\n"
        "• If you already received the document and need another, open it in My Document Requests and press Request another copy. It is a new request with the same details; it is checked and paid again.\n"
        "• Need a different number before paying? Tell the barangay staff."
    ),

    "staff_today": (
        "The list of waiting work is for barangay staff.\n"
        "\n"
        "• Your requests and where they are now are in My Document Requests.\n"
        "• Notices for you are under the bell at the top."
    ),

    "document_pickup_representative": (
        "SMART MASIPIT has no setting for naming someone else to claim your "
        "document. Before someone else goes, ask the barangay office (or use "
        "\"Ask barangay staff\") whether it is allowed and what they must "
        "bring, for example an authorization letter and IDs. I cannot confirm "
        "the barangay's rule on this."
    ),

    "account_change_email": (
        "If your email is not verified yet (you are still on the Verify your "
        "email page), you can change it there: press \"Wrong email address? "
        "Change it\", enter the right email, and a new code is sent. Once the "
        "account is verified, you cannot change it yourself; contact the "
        "barangay office or use \"Ask barangay staff\"."
    ),

    "admin_tools": (
        "Backups, Staff Roles and the Audit Log are for the barangay "
        "administrator only. For help with your account or access, contact "
        "the barangay administrator."
    ),

    "payment_info": (
        "The document fee is set by the barangay and is shown on the request form before you submit (per copy). \"Free\" means there is no fee.\n"
        "\n"
        "• Pay only once the request is Approved; you will be notified.\n"
        "• Pay at the barangay hall: in cash, or by GCash / Maya to the barangay's account. No extra fee.\n"
        "• The Treasurer gives you an Official Receipt (OR). The document is not released until it is paid.\n"
        "\n"
        "If you have an open request, what you still have to pay is shown below."
    ),

    "health_patient_record": (
        "The health worker (BHW) can register a patient, including on house visits and even without an online resident account. They first look for an existing resident record; if there is none, they add the resident and patient record after verifying the information. It does not make a second record of the same person, and the Secretary checks it. It does not create an online account."
    ),

    "health_consultation_history": (
        "Authorized health staff record consultations and review "
        "consultation history. Corrections or clarifications are "
        "recorded as addendums to preserve the original entry. "
        "Contact health staff about your own records. "
        "The chatbot cannot read consultation records."
    ),

    "health_immunization_record": (
        "Authorized health staff record and review immunization "
        "records and their correction history. Contact the Barangay "
        "Health Center about your own or your child's records. "
        "Confirm schedules and what to bring with health staff."
    ),

    "health_center_schedule": (
        "Health activities on the calendar are shown below, if there are "
        "any. Still confirm the exact consultation, immunization, and "
        "maternal service schedules with health staff."
    ),

    "health_privacy_access": (
        "Clinical records are accessible only to authorized health "
        "personnel. A resident account or ordinary barangay account "
        "does not provide access to clinical records. "
        "The chatbot cannot read patient records either."
    ),

    "health_no_advice": (
        "This chatbot provides guidance on using SMART MASIPIT. "
        "It does not provide diagnoses, interpretations of clinical "
        "readings, prescriptions, or medication dosages. "
        "Contact a qualified health professional about your "
        "health concern."
    ),

    "census_registration": (
        "A resident registry record and an online account are different. The Secretary, barangay staff, and the health worker (BHW) on house visits can add a resident record even if the person has no online account.\n"
        "\n"
        "• One record per person: the system checks whether you are already listed.\n"
        "• If you make an account later, the barangay links it to that same record after verification.\n"
        "• There is a Suffix field (Jr., Sr., III) on the form if it is part of the name."
    ),

    "census_requirements": (
        "The resident registry records a person's name, birth date, "
        "sex, sitio, address, and contact number if available. "
        "Authorized staff verify the information. Contact the "
        "barangay office for the exact supporting documents required."
    ),

    "census_household_update": (
        "Authorized barangay staff manage household records, "
        "membership, and household head assignments. Contact staff "
        "to request a transfer or correction. Resident accounts "
        "do not have self-service household editing."
    ),

    "census_duplicate_check": (
        "There should be one record per person. Before saving, the system looks for the same person even when the name is written differently: \"Ma.\" and \"Maria\", a missing second name, a Jr., or a small typo.\n"
        "\n"
        "• When it is almost surely the same person, no new record is made; the existing one is used.\n"
        "• If a BHW already registered you and you make an account, the account is linked to that same record.\n"
        "• Noticed two records of yours? Tell the barangay office so the Secretary can fix it."
    ),

    "census_summary": (
        "Authorized barangay personnel can view demographic "
        "summaries based on saved resident records. Contact the "
        "barangay office for report inquiries. The chatbot cannot "
        "retrieve live census figures."
    ),

    "census_not_official": (
        "The SMART MASIPIT census module is based on Barangay "
        "Masipit's local resident registry. It does not replace "
        "the official national census."
    ),

    "data_privacy": (
        "SMART MASIPIT uses permissions based on account roles. "
        "The chatbot cannot read resident, identity-verification, "
        "or health records. Do not send passwords, reset links, "
        "ID photos, PhilHealth numbers, or medical details in chat."
    ),

    "account_access": (
        "Select Create resident account on the landing page or "
        "Create an account on the login page. Enter the required "
        "information and complete the identity verification "
        "submission. Your account remains pending until reviewed "
        "by the Barangay Secretary or Captain. If you forgot your "
        "password, use Forgot your password."
    ),

    "barangay_operating_hours": (
        "Contact the barangay office for confirmed office hours and the "
        "holiday schedule. The pickup times shown on your request follow "
        "the office days and hours set by the barangay. If the office is "
        "closed on any day in the next 30 days, it is shown below."
    ),

    "out_of_scope": (
        "I am not sure how to answer that. I can help with using SMART MASIPIT: "
        "accounts, document requests and pickup, walk-in services, the resident "
        "registry, health modules, events, announcements, and the barangay "
        "location. Could you clarify your question?"
    ),

    "account_identity_verification": (
        "Use the identity verification form to capture the front and back of your valid ID and your selfie.\n"
        "\n"
        "1. Allow camera access in your browser. If it is blocked, allow it in the site permissions and reopen the capture step.\n"
        "2. In the selfie, hold your valid ID and follow the random instruction on screen (such as how many fingers to raise). It proves the person in the photo is you, not an old picture.\n"
        "3. If a photo is blurry, use Retake before submitting.\n"
        "\n"
        "The Secretary or Captain reviews it. Submit photos only through the verification form, not through this chatbot."
    ),

    "account_pending": (
        "The Secretary or Captain reviews resident accounts. "
        "Sign in to view Account Status and provide any missing "
        "verification evidence requested. Contact the barangay "
        "office for a follow-up. The chatbot cannot approve "
        "or view your application."
    ),

    "account_password_reset": (
        "On the login page, choose Forgot your password.\n"
        "\n"
        "1. Enter your registered email. A 6-digit code is sent (check the Spam folder too).\n"
        "2. Enter the code and your new password: at least 12 characters, with letters and numbers.\n"
        "\n"
        "The code works for 15 minutes. You can ask for a new one after a minute, up to 5 codes a day. Never give the code or your password to the chatbot."
    ),

    "document_walk_in": (
        "You can make a walk-in document request with or without "
        "an online account. Authorized staff will verify your "
        "identity and look for your resident record. If you "
        "do not have one, you must first be registered as a "
        "resident before staff encode the document request. "
        "The request still requires review and approval."
    ),

    "document_pickup": (
        "Wait for Ready for release; Approved does not yet mean the document can be picked up.\n"
        "\n"
        "• When it is ready, a pickup notice appears on your request and is emailed to the eligible account.\n"
        "• You can also choose a pickup time on the request page.\n"
        "• At the barangay office: bring one valid ID and show the QR code or reference number (Show QR in My Document Requests).\n"
        "\n"
        "If you have an open request, its status and pickup time are shown below."
    ),

    "document_additional_types": (
        "Select the appropriate certificate or permit in the "
        "document request form and complete the additional "
        "fields shown. For First-Time Jobseeker Certification, "
        "staff also review the signed oath and its reference. "
        "An unsigned draft is not a signed oath. Confirm "
        "eligibility and supporting requirements with the barangay."
    ),

    "health_maternal": (
        "The maternal records module is for authorized health staff.\n"
        "\n"
        "• Each pregnancy has its own record, with antepartum visits, supplements given (Td, iron, calcium, iodine, deworming), laboratory and ultrasound results, the delivery and postpartum visits.\n"
        "• There is a printable form, but it is still a draft until the official template is confirmed.\n"
        "\n"
        "Contact health staff for registration or a copy. The chatbot cannot view clinical details."
    ),

    "health_blood_pressure": (
        "Authorized health staff record blood pressure in the consultation form.\n"
        "\n"
        "• Systolic and diastolic have separate fields, in mmHg. Enter both values.\n"
        "• If it was not measured, leave both blank; do not invent a reading.\n"
        "\n"
        "Contact a health professional for interpretation of the result. The chatbot does not provide clinical interpretations."
    ),

    "barangay_location": (
        "On the SMART MASIPIT landing page, select Lokasyon. "
        "You will find a Google Maps view of Masipit Barangay "
        "Hall in Barangay Masipit, Calapan City, Oriental Mindoro. "
        "Select Get Directions to open Google Maps and enter "
        "your starting location."
    ),

    "system_overview": (
        "SMART MASIPIT is a web-based information system for Barangay Masipit. It covers:\n"
        "\n"
        "• the resident registry and household records\n"
        "• resident account registration and verification\n"
        "• document requests with pickup times and QR codes\n"
        "• health records: consultations, blood pressure, immunization, health history and maternal records\n"
        "• announcements and an events calendar\n"
        "\n"
        "Residents and authorized staff have different access according to their role."
    ),

    "chatbot_capabilities": (
        "I guide you in using SMART MASIPIT: accounts and verification, document requests and pickup times, walk-in services, the resident registry, health modules, ayuda, events, announcements, and phone notifications.\n"
        "\n"
        "• Below the answer you see the status of your own document requests and the ayuda recorded for your household.\n"
        "• If I cannot answer, you can pass the question on with \"Ask barangay staff\".\n"
        "• I cannot see health records, and I do not submit, edit or approve records.\n"
        "\n"
        "Do not send passwords, codes, valid IDs, selfies or clinical records here."
    ),

    "document_qr_code": (
        "Every open document request has its own QR code.\n"
        "\n"
        "1. Open My Document Requests and select Show QR (you can also keep it with Save image).\n"
        "2. Show it at the barangay office; staff scan it to open your request right away.\n"
        "\n"
        "There is also a personal barangay QR on My profile. Still bring a valid ID when you pick up the document, and do not post your QR online."
    ),

    "document_for_dependent": (
        "A linked parent or guardian can request documents for a child under 18 who has no account of their own.\n"
        "\n"
        "1. Barangay staff link the parent or guardian to the child's record.\n"
        "2. Once linked, choose the child's name in Request a document.\n"
        "3. The request appears in your My Document Requests marked as being for the child.\n"
        "\n"
        "When the child turns 13, they may create their own account."
    ),

    "account_minimum_age": (
        "You must be at least 13 years old to create your own "
        "SMART MASIPIT account. For a younger child, a linked "
        "parent or guardian can request documents for them. If "
        "the child is already on the barangay records and "
        "registers at 13, the Secretary or Captain connects the "
        "new account to the existing record during verification."
    ),

    "account_profile_settings": (
        "Open My profile by selecting your avatar at the top "
        "right. It shows your resident information, household, "
        "and account details. You can upload a profile photo "
        "(JPG, PNG, or WebP, up to 4 MB) and change your password "
        "with Change password; the new password must be at least "
        "12 characters. Other resident details are updated by "
        "barangay staff. To sign out, open the same avatar menu "
        "and choose Sign out (on a phone: Menu → Sign out)."
    ),

    "census_sitio": (
        "Barangay Masipit has seven sitios: Balaasan, Mataas na "
        "Kahoy (Road I), Centro, Irrigation Site, Masitao, "
        "Pulapog, and Road II. Choose the sitio where you "
        "currently live. If you moved to another sitio, contact "
        "barangay staff to update your record."
    ),
    "document_pickup_time": (
        "You can choose a pickup time once the request is Ready for release.\n"
        "\n"
        "1. Open the request in My Document Requests.\n"
        "2. Under Pickup time, choose a date and time from the open slots, then Save pickup time.\n"
        "3. To change or remove it: Change pickup time or Remove my pickup time.\n"
        "\n"
        "Slots follow the barangay's office days and hours, each slot takes a limited number of people, and there are no slots on days the office is closed. If no time fits, contact the barangay office."
    ),
    "account_two_factor": (
        "Two-factor sign-in is required for staff accounts; resident accounts sign in with a password only.\n"
        "\n"
        "To set it up (My profile → Two-factor sign-in):\n"
        "1. Scan the QR code with an authenticator app (for example Google or Microsoft Authenticator).\n"
        "2. Enter the code from the app.\n"
        "3. Keep the recovery codes safe.\n"
        "\n"
        "When signing in, enter the 6-digit code from the app. Tick Remember this device for 30 days only on your own device; Forget all devices in My profile undoes it.\n"
        "\n"
        "Lost your phone? Use a recovery code; if you have none, contact the administrator. Never share codes or recovery codes with the chatbot."
    ),
    "app_install": (
        "You can install SMART MASIPIT on your phone or computer like an app; there is no separate app in the Play Store or App Store.\n"
        "\n"
        "• Chrome or Edge: press Install app (or I-install ang app on the landing page) when it appears, or in the browser menu choose Install app or Add to Home screen.\n"
        "• iPhone: open it in Safari → Share → Add to Home Screen.\n"
        "\n"
        "Your account and features stay the same."
    ),
    "barangay_events": (
        "Upcoming public events of Barangay Masipit are on the landing page "
        "(Mga darating na event) and on the Events page. When signed in, "
        "open Calendar to see events month by month. Barangay officials "
        "post the events; some events are for staff only. Some upcoming "
        "events are shown below, if there are any."
    ),
    "barangay_announcements": (
        "Barangay notices are on the landing page (Mga abiso ng barangay) "
        "and on the Announcements page. They are grouped by category: "
        "General, Health, Event, Advisory and Emergency; pinned ones come "
        "first. The Barangay Secretary, Captain or administrator posts "
        "them. The latest notices are shown below, if there are any."
    ),
    "aid_programs": (
        "Aid or relief distributions are recorded by authorized barangay staff "
        "for each household, based on the resident registry. There is no online "
        "application for aid. The aid recorded for your household is shown "
        "below, if there is any. For schedules and who is included, contact the "
        "barangay office or watch the Announcements. Do not send personal or "
        "household details in the chat."
    ),
    "ask_barangay_staff": (
        "When I cannot answer your question, an \"Ask barangay staff\" button appears under the answer.\n"
        "\n"
        "1. Press it, edit the question if needed, and send it.\n"
        "2. Barangay staff will see it and answer.\n"
        "3. You get a notice (🔔, email, and a phone notification if turned on), and the answer is on the Assistant page under \"Mga tanong mo sa barangay\".\n"
        "\n"
        "Up to 3 questions can wait at a time. Do not include passwords, ID numbers or health details. For urgent help, visit or call the barangay office."
    ),
    "assistant_sleeping": (
        "When no one has used it for a while, the assistant goes to sleep to "
        "save resources. You can tell by the robot with closed eyes and \"zzz\". "
        "Opening the chat wakes it up, and it is usually ready in about a "
        "minute. That is why the first answer is slow, but the next ones are "
        "quick. If it says it is unavailable, wait a moment and try again."
    ),
    "barangay_officials": (
        "The officials of Barangay Masipit are the Punong Barangay (Captain), the "
        "Kagawad (Sangguniang Barangay Members), the Barangay Secretary and the "
        "Barangay Treasurer. The Punong Barangay's name "
        "is on the documents the barangay issues, and a Kagawad witnesses the "
        "Oath of Undertaking. Those currently recorded in SMART MASIPIT are "
        "shown below, if any."
    ),
    "notifications": (
        "Notices come three ways: the 🔔 at the top of the page, email, and phone notifications (push).\n"
        "\n"
        "To turn on phone notifications:\n"
        "1. Open My profile → Phone notifications.\n"
        "2. Press Turn on, and choose Allow when the browser asks.\n"
        "3. Do this on each phone you use.\n"
        "On iPhone: first tap Share → \"Add to Home Screen\", then open SMART MASIPIT from the Home Screen.\n"
        "\n"
        "You get a notice when your document is ready or not approved, when the barangay posts an emergency announcement, and a reminder about a day before your chosen pickup time (sent only between 7 AM and 8 PM).\n"
        "\n"
        "If nothing arrives: check whether notifications are blocked in your browser settings, and your email's Spam folder."
    ),
    "privacy_my_data": (
        "Your rights under the Data Privacy Act are in My profile → Data privacy.\n"
        "\n"
        "Download my data\n"
        "• A file with your account, resident record, household and document requests. You are asked for your password first.\n"
        "• Health records are not included: ask the Barangay Health Center for a copy.\n"
        "\n"
        "Close my account\n"
        "1. Press Request to close my account.\n"
        "2. Enter your password (and a reason if you like), and send it.\n"
        "3. The barangay administrator reviews it. You can cancel it while it is pending.\n"
        "Once approved: you can no longer sign in, and your email, password, profile photo and ID images are removed. Your resident record, household, issued documents and health records stay with the barangay as official records.\n"
        "\n"
        "The ID photos and selfie from your account application are deleted automatically 6 months after it is approved or rejected."
    ),
    "account_login_locked": (
        "Sign-in is blocked for a short time after many wrong passwords, so no one can guess their way into an account.\n"
        "\n"
        "• 5 wrong tries within a minute: wait one minute.\n"
        "• 10 wrong tries within 15 minutes: wait up to 15 minutes.\n"
        "• The login page shows how many seconds are left before you can try again.\n"
        "\n"
        "The block ends by itself; the barangay does not need to unlock it. If you do not remember your password, use Forgot your password instead of guessing. Do not share your password in the chat."
    ),
    "treasury": (
        "The Barangay Treasurer receives document fees and gives the Official Receipt (OR).\n"
        "\n"
        "• Pay once the request is Approved: at the barangay hall, in cash or by GCash / Maya to the barangay's account.\n"
        "• Ask for the OR; the document is not released until it is paid.\n"
        "• For other questions about barangay funds, ask at the barangay office."
    ),
    "witnessed_documents": (
        "The Oath of Undertaking is for First-Time Jobseekers and is sworn before a "
        "Kagawad (SB Member) as witness. Request it in the document request form; "
        "barangay staff choose the witnessing Kagawad when they prepare the document. "
        "The chosen Kagawad can see the oaths they witnessed under Witnessed documents "
        "in the menu."
    ),
}


ENGLISH_SPECIAL = {
    "clarify": (
        "What is your question about? Choose below, or write it out in "
        "full, for example: \"How much is a barangay clearance?\""
    ),
    "not_understood": (
        "Sorry, I did not understand the message. Try asking a full "
        "question, for example: \"How do I get a barangay clearance?\" or "
        "\"How do I choose a pickup time?\""
    ),

    "fallback": (
        "I am not sure how to answer that. Could you clarify "
        "your question? I can help with using SMART MASIPIT. "
        "For fees, requirements, and schedules, contact the "
        "barangay office."
    ),

    "rule:system_overview": ENGLISH_RESPONSES["system_overview"],

    "rule:bp_feature_scope": (
        "I can explain how the Blood Pressure section works "
        "in SMART MASIPIT: authorized health staff use it to "
        "record systolic and diastolic readings in consultation "
        "records. For a general explanation of blood pressure "
        "or the meaning of your reading, ask a health professional."
    ),

    "rule:bp_interpretation": (
        "The chatbot does not interpret blood pressure readings "
        "or provide diagnoses or medication advice. Contact a "
        "health professional about the meaning of your reading. "
        "The SMART MASIPIT BP feature allows authorized health "
        "staff to record readings."
    ),

    "rule:unsupported_payment": (
        "This chatbot provides information about SMART MASIPIT "
        "barangay services. It does not process or confirm "
        "payments for tuition, utility bills, or a community "
        "tax certificate / cedula. Contact the relevant school, "
        "service provider, or office responsible for the payment."
    ),

    "rule:unconfirmed_dental_service": (
        "I do not have confirmed information about dental "
        "service availability or schedules. Contact the "
        "Barangay Health Center or City Health Office "
        "to confirm."
    ),

    "rule:garbage_schedule": (
        "Garbage collection schedules are not included in "
        "the chatbot's current information. Contact the "
        "barangay office for the correct schedule in your area."
    ),

    "rule:unconfirmed_residency_duration": (
        "I do not yet have a confirmed Barangay Masipit policy "
        "on the minimum length of residence required for "
        "resident verification or individual services. "
        "Contact the Barangay Secretary or Captain and specify "
        "whether you need resident registration or a particular "
        "certificate. I cannot confirm a number of months "
        "without a verified barangay policy."
    ),
}
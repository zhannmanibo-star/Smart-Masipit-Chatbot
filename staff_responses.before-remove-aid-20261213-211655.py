"""
Answers for barangay staff (Secretary, Captain, barangay and health staff).

SMART MASIPIT sends audience="staff" when a staff account asks. For the
topics below, staff get these answers about their own pages; for every
other topic they get the usual answer. Only the answer changes, so the
model does not need retraining.

Each topic has a Filipino ("fil") and an English ("en") answer.
"""

STAFF_RESPONSES = {
    "document_qr_code": {
        "fil": (
            "Para mag-scan, buksan ang Scan QR sa menu at pindutin ang Start camera, tapos itapat sa QR "
            "sa phone o printout ng residente. Kung hindi mabasa, gamitin ang Type it instead para i-type "
            "ang code, o Scan from a photo para sa larawan ng QR. Ang QR ng request ay magbubukas ng mismong "
            "request; ang personal QR ay magpapakita ng resident record. Tingnan pa rin ang valid ID bago mag-release."
        ),
        "en": (
            "To scan, open Scan QR in the menu, press Start camera, and point it at the QR on the resident's "
            "phone or printout. If it cannot be read, use Type it instead to enter the code, or Scan from a "
            "photo for a picture of the QR. A request QR opens that request; a personal QR shows the resident "
            "record. Still check a valid ID before releasing."
        ),
    },
    "document_status": {
        "fil": (
            "Buksan ang Document Processing sa menu para makita ang lahat ng request ayon sa status: "
            "Submitted, Under review, Approved, Ready for release, Released, Rejected o Closed. "
            "Ang pulang bilang sa menu ay ang mga request na naghihintay ng review. "
            "Makikita sa ibaba ang bilang sa bawat status ngayon, kung mayroon."
        ),
        "en": (
            "Open Document Processing in the menu to see every request by status: Submitted, Under review, "
            "Approved, Ready for release, Released, Rejected or Closed. The red number in the menu shows "
            "requests waiting for review. The current count for each status is shown below, if there are any."
        ),
    },
    "document_request_process": {
        "fil": (
            "Sa Document Processing, buksan ang request at sundan ang mga hakbang: Start review, Approval decision (approve o reject na may dahilan), Prepare certificate, Mark ready for release, at Record actual release. Para sa residenteng pumunta sa barangay hall, gamitin ang walk-in request.\n"
            "\n"
            "• Copies: kung iba ang kailangang bilang, gamitin ang Change copies bago magbayad (sumusunod ang fee).\n"
            "• Ang printout ay may \"Copy 1 of N\" sa bawat kopya.\n"
            "• Pagkatapos ng release, File copy na lang ang mabubuksan (hindi valid; nakatala ang pagbukas).\n"
            "• Kailangan ng residente ng isa pang kopya? Another copy → New walk-in request with the same details."
        ),
        "en": (
            "In Document Processing, open the request and follow the steps: Start review, the Approval decision (approve, or reject with a reason), Prepare certificate, Mark ready for release, and Record actual release. For residents who come to the barangay hall, use a walk-in request.\n"
            "\n"
            "• Copies: if a different number is needed, use Change copies before payment (the fee follows).\n"
            "• The printout has \"Copy 1 of N\" on each copy.\n"
            "• After release only the File copy opens (not valid; opening it is logged).\n"
            "• The resident needs another copy? Another copy → New walk-in request with the same details."
        ),
    },
    "document_walk_in": {
        "fil": (
            "Sa Document Processing, piliin ang walk-in request. Hanapin ang resident record, tingnan ang "
            "valid ID ng residente, piliin ang dokumento at ilagay ang layunin. Pareho na itong dadaan sa "
            "review, approval at release gaya ng online request."
        ),
        "en": (
            "In Document Processing, choose walk-in request. Find the resident record, check the resident's "
            "valid ID, choose the document and enter the purpose. It then goes through review, approval and "
            "release like an online request."
        ),
    },
    "document_pickup": {
        "fil": (
            "Buksan ang Pickup schedule sa menu para makita kung sino ang kukuha at kailan. Pagdating ng "
            "residente, i-scan ang QR ng request o hanapin ito sa Document Processing, tingnan ang valid ID, "
            "saka pindutin ang Record actual release at ilagay kung sino ang tumanggap."
        ),
        "en": (
            "Open Pickup schedule in the menu to see who is coming and when. When the resident arrives, scan "
            "the request QR or find it in Document Processing, check a valid ID, then press Record actual "
            "release and enter who received it."
        ),
    },
    "document_pickup_time": {
        "fil": (
            "Sa Pickup schedule, buksan ang Pickup settings para itakda ang office days at hours, ang haba "
            "ng bawat slot, at ilan ang puwede bawat slot. Sa Closed dates, ilagay ang mga araw na sarado "
            "ang opisina (may dahilan). Sa What residents see, makikita ang mensaheng lalabas sa residente."
        ),
        "en": (
            "In Pickup schedule, open Pickup settings to set the office days and hours, the length of each "
            "slot, and how many people fit in a slot. Under Closed dates, add the days the office is closed "
            "(with a reason). What residents see shows the message residents will get."
        ),
    },
    "account_pending": {
        "fil": (
            "Buksan ang Account Approval sa menu. Sa bawat application, tingnan ang Identity evidence "
            "(harap at likod ng ID at selfie), hanapin o ikumpara sa Resident record, at i-approve kapag "
            "tugma. Kung hindi, i-reject na may malinaw na dahilan para alam ng residente ang aayusin. "
            "Secretary o Captain lamang ang puwedeng mag-approve."
        ),
        "en": (
            "Open Account Approval in the menu. For each application, check the Identity evidence (front and "
            "back of the ID and the selfie), find or compare the Resident record, and approve when they match. "
            "Otherwise reject it with a clear reason so the resident knows what to fix. "
            "Only the Secretary or Captain can approve."
        ),
    },
    "account_identity_verification": {
        "fil": (
            "Sa Account Approval, buksan ang application at tingnan ang Identity evidence: dapat malinaw ang "
            "harap at likod ng valid ID at tugma ang selfie sa larawan sa ID. Lagyan ng check ang identity "
            "confirmation bago mag-approve. Kung malabo, i-reject at sabihin sa dahilan kung ano ang ipapadala muli."
        ),
        "en": (
            "In Account Approval, open the application and check the Identity evidence: the front and back of "
            "the valid ID must be clear and the selfie must match the ID photo. Tick the identity confirmation "
            "before approving. If it is unclear, reject it and say in the reason what to send again."
        ),
    },
    "barangay_announcements": {
        "fil": (
            "Buksan ang Announcements sa menu para gumawa ng bagong abiso. Ilagay ang title, mensahe at "
            "category (hal. Health, Advisory, Emergency). Puwedeng i-pin para manatili sa itaas at maglagay "
            "ng expiry date para kusang mawala. Lalabas ito sa landing page at sa 🔔 ng mga residente."
        ),
        "en": (
            "Open Announcements in the menu to post a new notice. Enter the title, message and category "
            "(for example Health, Advisory, Emergency). You can pin it to keep it on top and set an expiry "
            "date so it disappears on its own. It shows on the landing page and in residents' 🔔."
        ),
    },
    "barangay_events": {
        "fil": (
            "Buksan ang Calendar sa menu at gumawa ng event: title, category, petsa at oras, at lugar. "
            "Piliin kung Public (makikita ng lahat) o para sa staff lamang. Lalabas ang public events sa "
            "landing page at sa kalendaryo ng mga residente."
        ),
        "en": (
            "Open Calendar in the menu and add an event: title, category, date and time, and place. "
            "Choose Public (everyone sees it) or staff only. Public events show on the landing page and "
            "in residents' calendar."
        ),
    },
    "census_household_update": {
        "fil": (
            "Buksan ang Households sa menu. Para gumawa ng bago, piliin ang head mula sa resident records, "
            "ang sitio at address. Sa household page, gamitin ang Manage members para magdagdag, maglipat o "
            "magtanggal ng member at ilagay ang relationship sa head. Naitatala ang bawat pagbabago sa History."
        ),
        "en": (
            "Open Households in the menu. To add one, choose the head from the resident records, the sitio and "
            "address. On the household page, use Manage members to add, move or remove members and set their "
            "relationship to the head. Every change is saved in History."
        ),
    },
    "census_registration": {
        "fil": (
            "Buksan ang Residents at piliin ang pagdagdag ng resident record. Ilagay ang pangalan, Suffix kung meron, birth date, sex, sitio at address.\n"
            "\n"
            "• Kapag halos tiyak na pareho ang tao, hindi ito ise-save; buksan ang lumang record. Kambal o talagang ibang tao? Secretary o Captain lang ang makakapagpatuloy, may dahilan na nakatala sa audit log.\n"
            "• Kapag posibleng pareho lang, i-check muna at lagyan ng tsek bago i-save.\n"
            "• Ang mga record na idinagdag ng BHW ay may Added by BHW · needs review: i-check at pindutin ang Mark reviewed.\n"
            "• Ang mga dating doble ay nasa Possible duplicates."
        ),
        "en": (
            "Open Residents and add a resident record. Enter the name, a Suffix if any, birth date, sex, sitio and address.\n"
            "\n"
            "• When it is almost surely the same person, it is not saved; open the existing record. Twins or really someone else? Only the Secretary or Captain can continue, with a reason kept in the audit log.\n"
            "• When it is only possibly the same, check first and tick the box before saving.\n"
            "• Records added by a BHW show Added by BHW · needs review: check them and press Mark reviewed.\n"
            "• Older doubles are listed under Possible duplicates."
        ),
    },
    "aid_programs": {
        "fil": (
            "Buksan ang Ayuda tracker sa menu. Gumawa ng programa (pangalan, ayudang ibibigay at petsa), "
            "tapos itala ang bawat household na nakatanggap at kung sino ang tumanggap. Isang beses lang "
            "puwedeng mabigyan ang bawat household sa isang programa. Puwedeng i-undo na may dahilan, "
            "i-close ang programa kapag tapos na, at i-download ang listahan."
        ),
        "en": (
            "Open Ayuda tracker in the menu. Create a program (name, what is given and the date), then record "
            "each household that received it and who received it. A household can be recorded once per "
            "program. You can undo an entry with a reason, close the program when done, and download the list."
        ),
    },
    "notifications": {
        "fil": (
            "Sa My profile, sa Phone notifications, pindutin ang Turn on para makatanggap ng abiso sa phone o "
            "computer kapag may bagong online document request o bagong account na kailangang i-verify (ayon sa "
            "inyong role). Walang ipinapadala mula 8 PM hanggang 7 AM; isang buod ang darating sa umaga. I-on ito "
            "sa bawat device. Lumalabas din sa pulang bilang sa menu ang mga naghihintay."
        ),
        "en": (
            "In My profile, under Phone notifications, press Turn on to get a notice on your phone or computer "
            "when a new online document request or a new account to verify comes in (depending on your role). "
            "Nothing is sent between 8 PM and 7 AM; you get one summary in the morning. Turn it on on each "
            "device. The red numbers in the menu also show what is waiting."
        ),
    },
    "treasury": {
        "fil": (
            "Sa Treasurer panel, bayad sa dokumento lang ang trabaho:\n"
            "\n"
            "• Document payments: itala ang OR ng mga approved na hindi pa bayad (Cash, GCash o Maya), o gawing libre na may dahilan.\n"
            "• Maling OR: sa Recently settled, pindutin ang Void OR at ilagay ang dahilan. Babalik ito sa To collect para maitala ang tamang OR. Hindi na mavo-void kapag na-release na.\n"
            "• Payments report: nakolekta bawat buwan, bawat dokumento at paraan ng bayad, may CSV.\n"
            "• Document fees at GCash / Maya: halaga bawat kopya at account ng barangay.\n"
            "\n"
            "Treasurer lang ang nakakapagtala at nakakapag-void; nakikita ito ng Punong Barangay at administrator."
        ),
        "en": (
            "In the Treasurer panel the work is document payments only:\n"
            "\n"
            "• Document payments: record the OR for approved requests that are not paid (Cash, GCash or Maya), or give one free with a reason.\n"
            "• Wrong OR: under Recently settled, press Void OR and give the reason. It goes back to To collect so you can record the right OR. It cannot be voided once the document is released.\n"
            "• Payments report: fees collected by month, document and payment method, with a CSV download.\n"
            "• Document fees and GCash / Maya: the fee per copy and the barangay's account.\n"
            "\n"
            "Only the Treasurer records and voids; the Punong Barangay and administrator can view."
        ),
    },
    "witnessed_documents": {
        "fil": (
            "Buksan ang Witnessed documents sa menu. Nakalista doon ang mga Oath of Undertaking kung saan kayo "
            "ang piniling Kagawad na saksi: reference number, pangalan ng first-time jobseeker, kailan inihanda, "
            "at status. Para sa pagtingin lang ito. Kung may maling pangalan, sabihan ang Barangay Secretary. "
            "Walang laman ang listahan hangga't hindi pa kayo napipiling saksi."
        ),
        "en": (
            "Open Witnessed documents in the menu. It lists the Oaths of Undertaking where you were chosen as the "
            "witnessing Kagawad: reference number, the first-time jobseeker's name, when it was prepared, and its "
            "status. It is view-only. If a name is wrong, tell the Barangay Secretary. The list stays empty until "
            "you are chosen as a witness."
        ),
    },
    "ask_barangay_staff": {
        "fil": (
            "Buksan ang Resident questions sa menu. Ang pulang bilang ay ang mga tanong na naghihintay. "
            "I-type ang sagot at pindutin ang Send answer, o isara ito gamit ang Close with this reason "
            "kung kailangang pumunta ang residente sa opisina. Makakatanggap ng abiso ang residente. "
            "Huwag humingi o magsama ng password, ID number o detalye ng kalusugan. Kapag naka-on ang "
            "Phone notifications sa My profile, may abiso rin kayo kapag may bagong tanong."
        ),
        "en": (
            "Open Resident questions in the menu. The red number shows the questions waiting. Type the "
            "answer and press Send answer, or close it with Close with this reason if the resident needs "
            "to visit the office. The resident is notified. Do not ask for or include passwords, ID numbers "
            "or health details. With Phone notifications on in My profile, you are also alerted when a new "
            "question comes in."
        ),
    },
    "barangay_officials": {
        "fil": (
            "Buksan ang Barangay officials sa menu (hihingin ulit ang password). Ilagay ang buong pangalan "
            "ng Punong Barangay. Ginagamit ito sa mga dokumento kapag walang Captain account; kung meron, "
            "ang pangalan sa account ang ginagamit. Idagdag din ang mga Kagawad para mapili sila bilang "
            "saksi sa Oath of Undertaking. Hindi nagbabago ang mga naihanda nang dokumento kapag pinalitan "
            "ang pangalan, at nakatala sa Audit log ang bawat pagbabago."
        ),
        "en": (
            "Open Barangay officials in the menu (your password is asked again). Enter the Punong Barangay's "
            "full name. It is used on documents while there is no Captain account; when there is one, the "
            "account's name is used. Add the Kagawad too, so they can be chosen as the witness of an Oath of "
            "Undertaking. Documents already prepared keep their names, and every change is in the Audit log."
        ),
    },
    "health_patient_record": {
        "fil": (
            "Buksan ang Health Records at pindutin ang + Register patient. Hanapin muna ang residente sa Find an existing resident.\n"
            "\n"
            "• Wala pang resident record (halimbawa sa pagbabahay-bahay)? Gamitin ang Patient has no resident record? Sinusuri ng system kung nasa listahan na ang tao; kapag halos tiyak na pareho, hindi ito ise-save.\n"
            "• Ang bagong record ay may marka para i-check ng Secretary; kapag gumawa ng account ang residente, iuugnay ito sa parehong record.\n"
            "• Sa patient profile: Consultations & BP, Health history, Immunizations at Maternal records."
        ),
        "en": (
            "Open Health Records and press + Register patient. First look for the resident under Find an existing resident.\n"
            "\n"
            "• No resident record yet (for example on a house visit)? Use Patient has no resident record? The system checks whether the person is already listed; when it is almost surely the same person, it is not saved.\n"
            "• The new record is marked for the Secretary to check; if the resident later makes an account, it is linked to that same record.\n"
            "• On the patient profile: Consultations & BP, Health history, Immunizations and Maternal records."
        ),
    },
    "health_consultation_history": {
        "fil": (
            "Buksan ang pasyente sa Health Records, tapos ang tab na Consultations & BP. Punan ang Record "
            "consultation, lagyan ng check ang pagkumpirma, at pindutin ang Save consultation. Hindi binubura o "
            "pinapalitan ang naka-save na consultation: para itama, magdagdag ng clarification sa entry na iyon, at "
            "mananatiling nakikita ang original. Nasa tab na Health history ang buong timeline ng pasyente."
        ),
        "en": (
            "Open the patient in Health Records, then the Consultations & BP tab. Fill in Record consultation, tick "
            "the confirmation box and press Save consultation. A saved consultation is never erased or replaced: to "
            "correct it, add a clarification to that entry, and the original stays visible. The Health history tab "
            "shows the patient's whole timeline."
        ),
    },
    "health_blood_pressure": {
        "fil": (
            "Sa tab na Consultations & BP ng pasyente, ilagay ang systolic at diastolic (mmHg) sa magkahiwalay na "
            "field kasama ng consultation, tapos Save consultation. Kung hindi nasukat, iwanang blanko ang dalawa; "
            "huwag maglagay ng hula. Para sa papel na kopya, pindutin ang Print BP record sa itaas ng page: "
            "lahat ng BP reading mula pinakaluma, may blangkong hilera at pirma. Hindi nagbibigay ang assistant "
            "ng interpretasyon ng reading."
        ),
        "en": (
            "On the patient's Consultations & BP tab, enter the systolic and diastolic values (mmHg) in their own "
            "fields with the consultation, then Save consultation. If it was not measured, leave both blank; do not "
            "guess a reading. For a paper copy, press Print BP record at the top of the page: every BP reading, "
            "oldest first, with blank rows and signature lines. The assistant does not interpret readings."
        ),
    },
    "health_immunization_record": {
        "fil": (
            "Buksan ang pasyente sa Health Records, tapos ang tab na Immunizations. Sa Record an administered "
            "vaccine, ilagay ang bakuna at mga detalye nito, tapos Save immunization record. Para itama ang isang "
            "record, gamitin ang correction form nito; naitatabi ang correction history at hindi nabubura ang "
            "lumang entry."
        ),
        "en": (
            "Open the patient in Health Records, then the Immunizations tab. Under Record an administered vaccine, "
            "enter the vaccine and its details, then Save immunization record. To correct a record, use its "
            "correction form; the correction history is kept and the old entry is not erased."
        ),
    },
    "health_maternal": {
        "fil": (
            "Buksan ang pasyente sa Health Records, tapos ang tab na Maternal records (sa babaeng pasyente lang).\n"
            "\n"
            "1. Gumawa ng hiwalay na maternal record bawat pagbubuntis at pindutin ang Save maternal record.\n"
            "2. Sa loob nito:\n"
            "• bawat check-up: Add antepartum visit\n"
            "• Td, FeSO4, CaCO3, iodine, deworming: Supplements given\n"
            "• ultrasound, CBC at blood type, urinalysis, RPR, HIV test, HBsAg: Laboratory and imaging tests\n"
            "• panganganak: Record the delivery (isang beses lang; LBW kapag mas mababa sa 2.5 kg ang timbang)\n"
            "• pagkatapos manganak: Add postpartum visit (lalabas lang kapag may delivery na)\n"
            "3. Mga pagtatama: Corrections and clarifications. Hindi binubura ang orihinal.\n"
            "\n"
            "Ang Print preview ay 2 pahina na may pirma ng midwife at nurse. Draft pa ito habang hinihintay ang official template."
        ),
        "en": (
            "Open the patient in Health Records, then the Maternal records tab (female patients only).\n"
            "\n"
            "1. Make a separate maternal record for each pregnancy and press Save maternal record.\n"
            "2. Inside it:\n"
            "• each check-up: Add antepartum visit\n"
            "• Td, FeSO4, CaCO3, iodine, deworming: Supplements given\n"
            "• ultrasound, CBC and blood type, urinalysis, RPR, HIV test, HBsAg: Laboratory and imaging tests\n"
            "• the birth: Record the delivery (once only; LBW when the weight is below 2.5 kg)\n"
            "• after the birth: Add postpartum visit (shown only once a delivery is recorded)\n"
            "3. Corrections: Corrections and clarifications. The original is kept.\n"
            "\n"
            "The Print preview has 2 pages with the midwife's and nurse's signatures. It is still a draft until the official template is confirmed."
        ),
    },
    "health_privacy_access": {
        "fil": (
            "Naitatala ang bawat pagbukas at pagbabago ng health record. Makikita ito sa Patient activity history "
            "sa profile ng pasyente, at sa Access History sa menu para sa lahat ng pasyente (may filter). Health "
            "staff lang ang may access sa clinical records; hindi kasama ang ibang barangay staff at ang assistant."
        ),
        "en": (
            "Every time a health record is opened or changed, it is logged. See Patient activity history on the "
            "patient's profile, or Access History in the menu for all patients (with filters). Only health staff "
            "can open clinical records; other barangay staff and the assistant cannot."
        ),
    },
    "census_summary": {
        "fil": (
            "Buksan ang Reports sa menu. Makikita doon ang na-release na dokumento bawat buwan at uri, ang mga "
            "request ngayong taon ayon sa resulta, at ang aktibong residente bawat sitio at age group. Pumili ng "
            "taon, at pindutin ang Download CSV para mabuksan sa Excel. Bilang lang ang laman, walang pangalan o "
            "health information. Makikita sa ibaba ang ilang bilang ngayon."
        ),
        "en": (
            "Open Reports in the menu. It shows documents released per month and type, this year's requests by "
            "outcome, and active residents per sitio and age group. Choose a year, and press Download CSV to open "
            "it in Excel. It has counts only, no names or health information. A few current numbers are shown below."
        ),
    },
    "document_copies": {
        "fil": (
            "Makikita sa request ang Copies at ang badge na Print N copies.\n"
            "\n"
            "• Change copies: puwede habang bukas ang request at hindi pa bayad. Ang fee ay sumusunod sa dating presyo bawat kopya; kinakansela ang hindi pa bayad na QR.\n"
            "• Ang hangganan para sa online request ay nasa Document fees → Copies per request (Secretary o Treasurer); sa walk-in, mas marami ang puwede.\n"
            "• Sa released na request: Another copy → New walk-in request with the same details."
        ),
        "en": (
            "The request shows Copies and a Print N copies badge.\n"
            "\n"
            "• Change copies: possible while the request is open and not paid. The fee follows the price per copy from when it was sent; an unpaid QR is cancelled.\n"
            "• The limit for online requests is in Document fees → Copies per request (Secretary or Treasurer); walk-ins may ask for more.\n"
            "• On a released request: Another copy → New walk-in request with the same details."
        ),
    },
    "payment_info": {
        "fil": (
            "Itinatakda ang fee sa Document fees (bawat kopya; Secretary o Treasurer). Binabayaran ito pagkatapos ng approval.\n"
            "\n"
            "1. Buksan ang Document payments. Nandoon ang mga approved na hindi pa bayad.\n"
            "2. Piliin ang paraan: Cash, GCash o Maya (ilagay ang reference number mula sa app ng barangay).\n"
            "3. Ilagay ang OR number at petsa, tapos i-save. Kapag mali ang OR, i-void ito sa Recently settled na may dahilan.\n"
            "\n"
            "Puwedeng gawing libre na may dahilan (Free of charge). Hindi mare-release ang dokumentong hindi pa bayad. Ang kabuuan ay nasa Payments report."
        ),
        "en": (
            "The fee is set in Document fees (per copy; Secretary or Treasurer). It is paid after approval.\n"
            "\n"
            "1. Open Document payments. Approved requests that are not paid are listed there.\n"
            "2. Choose how it was paid: Cash, GCash or Maya (enter the reference number from the barangay's app).\n"
            "3. Enter the OR number and date, then save. If the OR is wrong, void it under Recently settled with a reason.\n"
            "\n"
            "It can be given free with a reason (Free of charge). A document that is not paid cannot be released. Totals are in the Payments report."
        ),
    },
    "census_duplicate_check": {
        "fil": (
            "Iisang duplicate check ang gamit ng Residents, ng BHW at ng Account Approval: parehong birth date at apelyido, at tugmang pangalan (\"Ma.\"/\"Maria\", walang pangalawang pangalan, Jr., maliit na typo).\n"
            "\n"
            "• Para sa mga dating doble: Residents → Possible duplicates. Buksan ang dalawa, piliin ang itatabi, ilipat ang household o account, at hilingin sa Administrator na alisin ang isa.\n"
            "• Sa Account Approval, nasa itaas ng suggestions ang Very likely the same person; i-link ito imbes na gumawa ng bago."
        ),
        "en": (
            "Residents, the BHW and Account Approval use one duplicate check: same birth date and last name, and a matching first name (\"Ma.\"/\"Maria\", a missing second name, Jr., a small typo).\n"
            "\n"
            "• For older doubles: Residents → Possible duplicates. Open both, choose the one to keep, move the household or account, and ask the Administrator to remove the other.\n"
            "• In Account Approval, Very likely the same person is at the top of the suggestions; link it instead of making a new one."
        ),
    },
}

STAFF_RESPONSES["admin_tools"] = {
    "fil": (
        "Nasa Administration sa menu ang tatlo. Backups: pindutin ang Back up now para "
        "gumawa ng kopya ngayon (may awtomatiko rin araw-araw); hihingin ulit ang "
        "password bago ang Download, at 🔒 encrypted ito kapag may BACKUP_KEY. Staff "
        "Roles: hanapin ang approved na account sa Assign a role at piliin ang role; "
        "Remove role para tanggalin, at Reset 2FA kapag nawalan ng phone ang staff "
        "(magse-set up sila ulit sa susunod na sign-in). Audit Log: makikita kung sino "
        "ang gumawa ng ano at kailan, kasama ang sign-ins at failed sign-ins; may filter "
        "at Download CSV. Ang pag-restore ng backup ay ginagawa sa laptop gamit ang "
        "php artisan db:restore (nasa Backups page ang mga hakbang)."
    ),
    "en": (
        "All three are under Administration in the menu. Backups: press Back up now to "
        "make a copy now (one is also made automatically each day); the password is "
        "asked again before Download, and the file is 🔒 encrypted when BACKUP_KEY is "
        "set. Staff Roles: find the approved account under Assign a role and choose the "
        "role; Remove role takes it away, and Reset 2FA is for staff who lost their "
        "phone (they set it up again at the next sign-in). Audit Log: who did what and "
        "when, including sign-ins and failed sign-ins, with filters and Download CSV. "
        "Restoring a backup is done on a laptop with php artisan db:restore (the steps "
        "are on the Backups page)."
    ),
}

# Which part of the system each staff answer is about. The staff answer is
# used only when SMART MASIPIT says the user can work in that part; others
# (for example health staff asking about document processing) get the
# usual answer.
STAFF_AREAS = {
    "census_duplicate_check": "residents",
    "payment_info": "treasury",
    "document_copies": "documents",
    "document_qr_code": "documents",
    "document_status": "documents",
    "document_request_process": "documents",
    "document_walk_in": "documents",
    "document_pickup": "documents",
    "document_pickup_time": "pickup_settings",
    "account_pending": "verification",
    "account_identity_verification": "verification",
    "barangay_announcements": "announcements",
    "barangay_events": "events",
    "census_household_update": "households",
    "census_registration": "residents",
    "aid_programs": "households",
    "notifications": "documents",
    "treasury": "treasury",
    "witnessed_documents": "witnessed",
    "ask_barangay_staff": "inquiries",
    "barangay_officials": "officials",
    "health_patient_record": "health",
    "health_consultation_history": "health",
    "health_blood_pressure": "health",
    "health_immunization_record": "health",
    "health_maternal": "health",
    "health_privacy_access": "health",
    "census_summary": "reports",
    "admin_tools": "admin",
}

KNOWN_AREAS = frozenset(STAFF_AREAS.values())

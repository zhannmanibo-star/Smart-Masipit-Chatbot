# SMART MASIPIT Chatbot (pracml)

The virtual assistant of **SMART MASIPIT**, the barangay system of Barangay
Masipit, Calapan City. It answers questions about using the system in
Filipino, English and Taglish.

It is a small FastAPI service with a scikit-learn model (TF-IDF + logistic
regression) that picks the **topic** of a question and returns that topic's
written answer. It does not write new text, and it never sees names, accounts
or records. The model reads letter pieces (so typos and text-speak still match)
and whole words. It answers only when at least 58% sure (`THRESHOLD` in
`chatbot_engine.py`); below that it shows up to three topic buttons, and for a
short unclear message it asks back what the question is about. SMART MASIPIT (Laravel) calls it and adds the live details under
the answer (the user's own requests, events, officials).

```
Resident / staff ──► SMART MASIPIT (Railway) ──POST /chat + X-API-Key──► this service (Render)
                       adds live details,                                  topic + answer
                       links and buttons    ◄──────────────────────────────
```

---

## Contents

1. [Files](#files)
2. [Local setup](#local-setup)
3. [Environment variables](#environment-variables)
4. [API](#api)
5. [Adding or fixing a topic](#adding-or-fixing-a-topic)
6. [Tests and targets](#tests-and-targets)
7. [Deploying on Render](#deploying-on-render)
8. [Rules to keep](#rules-to-keep)

---

## Files

| File | What it is |
|---|---|
| `intents.json` | The topics: example questions (`patterns`) and the Filipino answer (`responses`) |
| `english_responses.py` | English answer of each topic |
| `staff_responses.py` | Answers for staff about their own pages, and the staff area each one needs |
| `suggestion_labels.py` | Button labels for "Ito ba ang ibig mong sabihin?" |
| `chatbot_engine.py` | Text clean-up, rules (greeting, language switch), the model, suggestions, follow-ups |
| `api.py` | The web service (`/health`, `/chat`, `/followup-priority`, …) |
| `followup_priority.py` | Who to visit first on the BP & blood sugar list: rules, and a logistic regression model checked against them |
| `train.py` | Trains the model, writes `intent_model.joblib`, `responses.json`, `training_metrics.json` |
| `intent_model.joblib`, `responses.json` | The trained model and answers the service loads (commit them) |
| `real_questions.csv`, `staff_questions.csv`, `followup_questions.csv` | Test questions (never used for training) |
| `test_*.py`, `evaluate_assistant.py` | Tests (see below) |
| `add_*.py`, `strengthen_*.py`, `clarify_*.py`, `expand_*.py` … | Scripts that added topics or examples, kept as a record; each made a backup `intents.before-*.json` |
| `chatbot.py`, `user_test.py` | Chat in the terminal; a guided manual test |
| `unanswered_questions.csv` | Questions the service could not answer (not in Git; may contain personal details) |

## Local setup

Use the same library versions as Render (`requirements.txt`), so the model
file works the same way there. The model was trained with Python 3.13.

```powershell
python -m venv .api-venv
.api-venv\Scripts\activate
pip install -r requirements.txt
pip install pandas matplotlib     # only needed for train.py and the tests
```

Chat in the terminal:

```powershell
python chatbot.py
```

Run the web service (set a key of 32+ characters in this window first; do not
commit it):

```powershell
$env:CHATBOT_API_KEY = "<a long random key>"
uvicorn api:app --reload
```

## Environment variables

| Variable | Purpose |
|---|---|
| `CHATBOT_API_KEY` | Required, at least 32 characters. The service will not start without it. Must be the same value as `CHATBOT_API_KEY` in SMART MASIPIT. |
| `CHATBOT_LOG_UNANSWERED` | `0` turns off `unanswered_questions.csv`. On Render the file is lost on every restart; SMART MASIPIT keeps its own list (Administration → Assistant Feedback → Not answered). |

Never commit `.env` or a key.

## API

| Endpoint | Use |
|---|---|
| `GET /health` | Returns `{"status": "ok"}`. No key needed. SMART MASIPIT calls it to wake the service. |
| `GET /topics` | Needs header `X-API-Key`. The topics with the labels of their suggestion buttons, for "Teach the chatbot" in SMART MASIPIT. |
| `GET /answers?tags=a,b` | Needs header `X-API-Key`. The usual resident answers (Filipino and English) of up to 20 topics, for the offline pack SMART MASIPIT keeps on residents' phones. |
| `POST /chat` | Needs header `X-API-Key`. Body: `message` (required); `intent` + `asked` when a suggestion or quick question was pressed; `lang`, `previous`, `context` for language and follow-ups; `staff_areas` for staff answers. Returns `reply`, `intent`, `suggestions`, `lang`, `answer_key`, `chosen_lang`, `context`. |

| `POST /followup-priority` | Needs header `X-API-Key`. Numbers only, no names: `patients` (a random `key` with latest BP, FBS, RBS, `days_since`, `systolic_change`, `age`, `risks`) and `history` (the same numbers for past readings with `high_next`). Returns `method` (`model` or `rules`), `note`, `check` (AUC of the model and of the rules) and `patients` from first to visit, each with `score`, `level` and `reasons` as codes. |

`intent` is `unknown` (not understood or unsure) or `out_of_scope` when the
question was not answered; SMART MASIPIT then offers "Itanong sa barangay staff".

The interactive API docs are turned off on purpose.

## Adding or fixing a topic

1. Write a script like `add_assistant_topics.py` (new topic) or
   `strengthen_staff_topics.py` (more examples). It must back up
   `intents.json` first and refuse duplicate examples.
2. Add the English answer to `english_responses.py`, a staff answer and its
   area to `staff_responses.py` if staff need one, and a label to
   `suggestion_labels.py`.
3. Add a few **new** test questions to `real_questions.csv` or
   `staff_questions.csv`.
4. Run the script, then retrain and test:

   ```powershell
   python <your_script>.py
   python train.py
   python test_real_questions.py
   python test_staff_questions.py
   python test_exam.py
   python test_followups.py
   python test_conversation.py
   python evaluate_assistant.py
   ```

5. Compare with the results before the change. **Keep it only if no old test
   question got worse.** Then commit the script, the backup, `intents.json`,
   the model and the result files, and push.

`train.py` gives the same model every time for the same data, so results can
be compared fairly.

## Teaching it from real missed questions

In SMART MASIPIT, **Administration → Assistant Feedback**, an admin opens
**Teach the chatbot** under a 🤔 or 👎 question, removes any name or number,
picks the right topic and presses **Add**. **Download for the chatbot** gives
`new_examples.json`. Put it in this folder and run:

```powershell
python add_from_feedback.py new_examples.json
```

It leaves out questions with an unknown topic, already in the training, or
close to a test or exam question (and says which), masks emails and long
numbers, then retrains and runs every test before and after. It keeps the new
model only if no test got more wrong answers, the exam and the real questions
did not go down, and the conversation checks pass; otherwise it puts every
file back. If it was kept, commit and push. `python test_add_from_feedback.py`
checks this script.

The tests cannot catch every wrong topic, so look at the list before
downloading.

## Tests and targets

| Test | What it checks |
|---|---|
| `test_real_questions.py` | Resident questions written apart from the training data → `real_questions_metrics.json` |
| `test_staff_questions.py` | Staff questions, with all staff areas → `staff_questions_metrics.json` |
| `test_exam.py` | Held-out exam written December 12, 2026 before the strengthening; never add these questions to training → `exam_metrics.json` |
| `test_followups.py` | Short follow-ups ("magkano naman?") alone and with the previous question |
| `test_conversation.py` | Rules, language switch, the API (key, validation, staff answers) |
| `test_followup_priority.py` | Cut-offs of the follow-up priority rules, when the model is used, and `POST /followup-priority` |
| `train.py` / `evaluate_assistant.py` | Cross-validation of the model, and of the whole assistant with suggestions |
| `confusion_report.py` | Which topics the model mixes up most, with example questions → `confusion_report.csv` |
| `review_feedback.py` | Turns the Assistant Feedback CSV from SMART MASIPIT into a list for a person to label |

Targets and results (December 1, 2026; 246 resident and 100 staff test questions):

| Measure | Target | Residents | Staff |
|---|---|---|---|
| Wrong answer (answered with confidence but wrong) | ≤ 5% | 0.4% | 0% |
| Right answer or right suggestion | ≥ 90% | 98.7% | 99.0% |
| Right answer directly | ≥ 80% | 82.3% | 82.0% |
| Not answered | ≤ 5% | 1.3% | 1.0% |
| Out-of-scope questions refused | ≥ 95% | 92.9% (13 of 14) | — |

The one wrong answer is "dito ba magbabayad ng amilyar" (real property tax is
paid to the municipality, but the model answers with document fees).
These test questions were written by the developers, so real use will score
lower. After deployment, measure real use in SMART MASIPIT (Administration →
Assistant Feedback): 👍 rate ≥ 80% and not answered ≤ 10%.

## Deploying on Render

- Web Service from this GitHub repository, Python.
- Build command: `pip install -r requirements.txt`
- Start command (check that Render uses this): `uvicorn api:app --host 0.0.0.0 --port $PORT`
- Environment: `CHATBOT_API_KEY` (same as SMART MASIPIT).
- Every push redeploys. Wait for **Live** before deploying a SMART MASIPIT
  change that needs it (see the rules below).
- On the free plan the service sleeps after about 15 minutes without requests
  and takes up to a minute to wake. SMART MASIPIT shows the assistant asleep
  (zzz) and wakes it when the chat is opened.

## Rules to keep

- **Staff areas must match.** The list in `api.py` (`staff_areas`) and in
  `staff_responses.py` must contain every area SMART MASIPIT sends
  (`App\Support\ChatbotActions::STAFF_AREAS`). An unknown area is refused, so
  **deploy this service first** when adding one.
- **Never train on the test questions.** Write new sentences for training.
- **No personal data in training files.** Do not add real names, numbers or
  addresses to `intents.json`.
- **Keep the library versions** in `requirements.txt` the same as the ones
  used to train, or retrain after changing them.
- **The chatbot only guides.** It does not see or change records; answers
  must not promise anything only staff can decide.

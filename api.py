import csv
import os
import re
import secrets
import threading
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from chatbot_engine import (
    ChatbotEngine,
    MAX_MESSAGE_LENGTH,
)
from suggestion_labels import SUGGESTION_LABELS


# ---- Log of questions the chatbot could not answer ----------------------
# Each row is a question that got "Hindi ko pa matiyak" (with or without
# suggestion buttons), or a suggestion the user picked. Use it to find
# real questions worth adding to intents.json, then retrain.
# No user name or account is recorded; emails and long numbers are masked.
# Turn off with CHATBOT_LOG_UNANSWERED=0.
LOG_FILE = Path(__file__).resolve().parent / "unanswered_questions.csv"
LOG_COLUMNS = [
    "time", "action", "question", "model_guess",
    "confidence", "suggestions_offered", "picked_topic",
]
_log_lock = threading.Lock()

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
LONG_NUMBER = re.compile(r"\d[\d\s-]{5,}\d")


def mask(text: str) -> str:
    text = EMAIL.sub("[email]", text)
    return LONG_NUMBER.sub("[number]", text)


def log_unanswered(**row) -> None:
    if os.environ.get("CHATBOT_LOG_UNANSWERED", "1") == "0":
        return

    row["time"] = datetime.now().isoformat(timespec="seconds")
    row["question"] = mask(row.get("question") or "")

    try:
        with _log_lock:
            new_file = not LOG_FILE.exists()
            # utf-8-sig so Excel shows Filipino text correctly.
            with LOG_FILE.open("a", newline="", encoding="utf-8-sig" if new_file else "utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=LOG_COLUMNS)
                if new_file:
                    writer.writeheader()
                writer.writerow({key: row.get(key, "") for key in LOG_COLUMNS})
    except OSError:
        # Logging must never break the chat.
        pass


@asynccontextmanager
async def lifespan(app: FastAPI):
    api_key = os.environ.get("CHATBOT_API_KEY", "")

    if len(api_key) < 32:
        raise RuntimeError(
            "Set CHATBOT_API_KEY to at least 32 characters "
            "before starting the API."
        )

    app.state.engine = ChatbotEngine()
    app.state.api_key = api_key

    yield


app = FastAPI(
    title="SMART MASIPIT Chatbot",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)


class ChatInput(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
    )
    # Set when the user taps a suggestion button: answer that topic directly.
    intent: str | None = Field(
        default=None,
        pattern=r"^[a-z_]{1,60}$",
    )
    # The question that led to the suggestion (for the unanswered log).
    asked: str | None = Field(
        default=None,
        max_length=MAX_MESSAGE_LENGTH,
    )
    # Language the user chose earlier with "english please" or "tagalog po".
    lang: Literal["fil", "en"] | None = None
    # answer_key of the last reply, so "english please" can repeat it.
    previous: str | None = Field(
        default=None,
        max_length=200,
        pattern=r"^[a-z_:|,]{1,200}$",
    )
    # The user's previous question, so short follow-ups like
    # "magkano naman" can be understood.
    context: str | None = Field(
        default=None,
        max_length=MAX_MESSAGE_LENGTH,
    )
    # Parts of the system a staff user works in, so staff get answers about
    # their own pages (see staff_responses.py). Empty for residents.
    staff_areas: list[
        Literal["documents", "pickup_settings", "verification", "announcements", "events", "households", "residents", "treasury", "witnessed", "officials", "inquiries", "health", "reports", "admin"]
    ] = Field(default_factory=list, max_length=10)


class Suggestion(BaseModel):
    intent: str
    label: str


class ChatOutput(BaseModel):
    reply: str
    intent: str
    suggestions: list[Suggestion] = []
    # Language of this reply, and which answer it is (send it back as
    # "previous" with the next message).
    lang: Literal["fil", "en"] = "fil"
    answer_key: str = ""
    # Set when the user asked for a language: keep sending it as "lang".
    chosen_lang: Literal["fil", "en"] | None = None
    # Send this back as "context" with the next message.
    context: str = ""


def next_context(body: ChatInput, result) -> str:
    """The question text that the next short follow-up refers to."""
    earlier = (body.context or "").strip()

    if body.intent:
        text = body.message
    elif result.source in {"rule:language_switch", "rule:smalltalk", "model:not_understood"}:
        text = earlier
    elif result.source == "model:context":
        text = f"{earlier} {body.message}"
    else:
        text = body.message

    return " ".join(text.split())[-MAX_MESSAGE_LENGTH:]


@app.get("/health")
def health():
    return {"status": "ok"}


def check_key(x_api_key: str | None) -> None:
    if not secrets.compare_digest(
        (x_api_key or "").encode("utf-8"),
        app.state.api_key.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
        )


@app.get("/topics")
def topics(x_api_key: str | None = Header(default=None)):
    """
    The topics the chatbot knows, with the labels of its suggestion
    buttons, for SMART MASIPIT's "Ituro sa chatbot" (an admin picks the
    right topic for a question it missed). Same API key as /chat.
    """
    check_key(x_api_key)

    tags = sorted(app.state.engine.responses)
    labels = {
        "out_of_scope": ("Hindi sakop ng SMART MASIPIT", "Not about SMART MASIPIT"),
        **SUGGESTION_LABELS,
    }

    return {
        "topics": [
            {
                "tag": tag,
                "fil": labels.get(tag, (tag, tag))[0],
                "en": labels.get(tag, (tag, tag))[1],
            }
            for tag in [*tags, *(["out_of_scope"] if "out_of_scope" not in tags else [])]
        ]
    }


@app.get("/answers")
def answers(tags: str = "", x_api_key: str | None = Header(default=None)):
    """
    The usual resident answers, in Filipino and English, of up to 20 topics
    (?tags=a,b,c), for SMART MASIPIT's offline pack: common questions kept
    on the resident's phone. Same API key as /chat.
    """
    check_key(x_api_key)

    wanted = [tag for tag in dict.fromkeys(tags.split(",")) if tag]
    if not wanted or len(wanted) > 20 or not all(re.fullmatch(r"[a-z_]{1,60}", tag) for tag in wanted):
        raise HTTPException(status_code=422, detail="Give 1 to 20 topics.")

    engine = app.state.engine
    found = {}
    for tag in wanted:
        try:
            found[tag] = {
                "fil": engine.answer_intent(tag, "", "fil", None).reply,
                "en": engine.answer_intent(tag, "", "en", None).reply,
            }
        except ValueError:
            continue

    return {"answers": found}


@app.post("/chat", response_model=ChatOutput)
def chat(
    body: ChatInput,
    x_api_key: str | None = Header(default=None),
):
    check_key(x_api_key)

    engine = app.state.engine

    try:
        if body.intent:
            result = engine.answer_intent(body.intent, body.message, body.lang, body.staff_areas)
        else:
            result = engine.get_response(body.message, body.lang, body.previous, body.context, body.staff_areas)
    except ValueError as exception:
        raise HTTPException(
            status_code=422,
            detail=str(exception),
        ) from exception

    if body.intent:
        log_unanswered(
            action="picked_suggestion",
            question=body.asked or "",
            picked_topic=body.intent,
        )
    elif result.source in {"model:fallback", "model:out_of_scope", "model:not_understood"}:
        log_unanswered(
            action="suggested" if result.suggestions else "no_answer",
            question=body.message,
            model_guess=result.intent,
            confidence=(
                f"{result.confidence:.2f}"
                if result.confidence is not None else ""
            ),
            suggestions_offered=" | ".join(result.suggestions),
        )
    elif result.source == "model:clear_winner":
        # Answered below the usual confidence (clear winner): kept so the
        # answers can be checked later.
        log_unanswered(
            action="answered_clear_winner",
            question=body.message,
            model_guess=result.intent,
            confidence=f"{result.confidence:.2f}",
        )

    language = 1 if result.lang == "en" else 0

    return ChatOutput(
        reply=result.reply,
        intent=result.intent,
        suggestions=[
            Suggestion(intent=tag, label=SUGGESTION_LABELS[tag][language])
            for tag in result.suggestions
            if tag in SUGGESTION_LABELS
        ],
        lang=result.lang,
        answer_key=result.key,
        chosen_lang=result.chosen_lang,
        context=next_context(body, result),
    )
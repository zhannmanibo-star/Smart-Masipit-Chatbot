"""
Search of the barangay's public posts (announcements, calendar events) for
questions the chatbot has no topic for, e.g. "may libreng bakuna ba sa
Sabado?" when an announcement says so.

SMART MASIPIT sends the question with the posts the public can already see
(no personal data). Each post is scored by TF-IDF cosine similarity
(scikit-learn) of whole words and of letter pieces (for typos and Taglish),
after the chatbot's own normalize_text. A post counts only when the score
reaches MIN_SCORE and it shares a real word with the question (not only
"po", "ang", "the"), so the chatbot does not guess. The best sentence of
the post is returned as the answer.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from chatbot_engine import normalize_text

MIN_SCORE = 0.16
MAX_RESULTS = 2
SNIPPET_LENGTH = 320

# Words that say nothing about the topic (Filipino and English).
STOPWORDS = set("""
a an and are as at be by for from has have how i if in is it its me my of on or that the this to was we what when where which who will with you your
there their they them do does did can could would should about any some po opo ba ang ng nang mga sa si ni kay kina ay at na pa din rin daw raw lang
naman nga kasi ko ako mo ikaw ka kayo tayo kami sila siya niya nila natin namin ninyo nyo ito iyan iyon yan yun yung ung dito diyan doon jan don
may mayroon meron wala hindi di oo paano pano bakit saan kailan ano anong sino sinong ilan magkano gaano para kung kapag pag pwede puwede ba't
""".split())

# Words found in most posts: a post is not "about" the question only
# because both say "barangay" or "libre".
GENERIC = set("""
barangay brgy masipit calapan libre libreng free oras araw linggo residente residents hall court covered sitio schedule
lahat tao para mga gawin kailangan dalhin bukas sarado open closed
""".split())

# Filipino and English words for the same thing, so either finds the post.
SYNONYMS = {
    "kuryente": "brownout power outage", "brownout": "kuryente power outage",
    "tubig": "water", "water": "tubig",
    "bakuna": "vaccine vaccination", "vaccine": "bakuna", "pabakuna": "bakuna vaccine", "bakunahan": "bakuna vaccine",
    "bata": "kids children", "kids": "bata", "anak": "bata",
    "basura": "garbage", "garbage": "basura",
    "bagyo": "typhoon", "typhoon": "bagyo",
    "december": "disyembre", "disyembre": "december", "pasko": "christmas disyembre", "christmas": "pasko",
    "january": "enero", "enero": "january",
    "office": "opisina", "opisina": "office", "hours": "oras",
    "buntis": "prenatal pregnant", "pregnant": "buntis prenatal",
    "aso": "dog rabies", "pusa": "cat rabies",
    "lolo": "senior", "lola": "senior", "senior": "lolo lola",
    "pera": "pension assistance", "scholarship": "educational assistance",
    "linis": "clean-up", "paglilinis": "clean-up",
    "pulong": "assembly meeting", "meeting": "pulong assembly",
}


@dataclass
class Post:
    id: str
    title: str
    text: str


def _words(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9ñ]+", normalize_text(text)) if w not in STOPWORDS and len(w) >= 3]


def _expand(question: str) -> str:
    """The question with the other-language words for its words added."""
    extra = [SYNONYMS[w] for w in re.findall(r"[a-z0-9ñ]+", normalize_text(question)) if w in SYNONYMS]
    return normalize_text(" ".join([question, *extra]))


def _related(a: str, b: str) -> bool:
    """Same word, or one inside the other (Filipino affixes: bakuna / pagbabakuna)."""
    if a == b:
        return True
    short, long = (a, b) if len(a) <= len(b) else (b, a)
    return len(short) >= 4 and short in long


def _shares_a_word(question: list[str], post: list[str]) -> bool:
    """A real topic word in common (not only "barangay", "libre", "oras")."""
    return any(_related(q, p) for q in question if q not in GENERIC for p in post if p not in GENERIC)


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [p.strip() for p in parts if len(p.strip()) >= 3]


def _snippet(question: str, post: Post, words: TfidfVectorizer) -> str:
    sentences = _sentences(post.text) or [post.text.strip()]
    if len(sentences) == 1:
        best = sentences[0]
    else:
        scores = cosine_similarity(
            words.transform([normalize_text(question)]),
            words.transform([normalize_text(s) for s in sentences]),
        )[0]
        i = int(np.argmax(scores))
        best = " ".join(sentences[i:i + 2])  # the best sentence and the next one
    best = " ".join(best.split())
    return best if len(best) <= SNIPPET_LENGTH else best[: SNIPPET_LENGTH - 1].rsplit(" ", 1)[0] + "…"


def search(question: str, posts: list[Post], limit: int = MAX_RESULTS) -> list[dict]:
    if not posts or not question.strip():
        return []

    documents = [normalize_text(f"{p.title}. {p.title}. {p.text}") for p in posts]  # the title counts twice
    query = _expand(question)

    words = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), sublinear_tf=True,
                            stop_words=sorted(STOPWORDS), token_pattern=r"(?u)\b[a-z0-9ñ]{2,}\b")
    letters = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    try:
        word_matrix = words.fit_transform(documents)
    except ValueError:  # only stopwords in every post
        return []
    letter_matrix = letters.fit_transform(documents)

    scores = 0.6 * cosine_similarity(words.transform([query]), word_matrix)[0] \
        + 0.4 * cosine_similarity(letters.transform([query]), letter_matrix)[0]

    question_words = _words(query)
    found = []
    for i in np.argsort(-scores):
        score = float(scores[i])
        if score < MIN_SCORE or len(found) >= limit:
            break
        post = posts[i]
        if not _shares_a_word(question_words, _words(f"{post.title} {post.text}")):
            continue
        found.append({"id": post.id, "score": round(score, 3), "snippet": _snippet(question, post, words)})
    return found

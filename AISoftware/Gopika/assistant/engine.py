"""
AI Assistant Engine
===================
This module contains the "brains" of the assistant.

It is designed to work in TWO modes:

1. **Online / API mode** – if an OPENAI_API_KEY environment variable is set
   (and the `openai` package is installed) the assistant sends the engineered
   prompt to a real language model. This is the intended production behaviour
   for the Prompt Engineering project.

2. **Offline / local mode (default)** – when no API key is present the
   assistant still works fully using self-contained, rule-based engines:
     * a real extractive text summarizer (word-frequency sentence scoring),
     * a small built-in knowledge base for factual questions,
     * template-based creative writing,
     * a curated advice/tips database.

   This guarantees the project runs out-of-the-box for a demo or evaluation
   without any paid API, while still supporting real AI when configured.
"""

import os
import re
import random

from .prompts import get_function

# ---------------------------------------------------------------------------
# Optional OpenAI integration
# ---------------------------------------------------------------------------

def _openai_available():
    return bool(os.environ.get("OPENAI_API_KEY"))


def _ensure_tls_trust():
    """
    Make Python trust the OS certificate store when available.

    On some machines (antivirus or corporate/school networks that inspect
    HTTPS) Python's default CA bundle doesn't include the interceptor's root
    certificate, causing SSL 'CERTIFICATE_VERIFY_FAILED' errors. The optional
    `truststore` package routes verification through the OS trust store, which
    already contains that certificate. It's a no-op if truststore isn't
    installed or has already been injected.
    """
    try:
        import truststore
        truststore.inject_into_ssl()
    except Exception:
        pass


def _call_openai(prompt_text):
    """Send an engineered prompt to OpenAI. Returns text or raises."""
    _ensure_tls_trust()
    from openai import OpenAI  # imported lazily so offline mode needs no dep

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt_text}],
        temperature=0.7,
        max_tokens=600,
    )
    return resp.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Local (offline) engines
# ---------------------------------------------------------------------------

_STOPWORDS = set(
    """a an the and or but if while of to in on at for with without from by as is are was were
    be been being this that these those it its they them their there here he she his her you your
    i we our us do does did have has had not no so than then too very can will just about into over
    up down out off more most such only own same each other which who whom whose what when where why
    how all any both few many some more""".split()
)


def _sentences(text):
    # Split on sentence terminators while keeping it simple and robust.
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def summarize_offline(text, max_sentences=3):
    """A genuine extractive summarizer using word-frequency scoring."""
    text = text.strip()
    if not text:
        return "Please provide some text to summarize."

    sentences = _sentences(text)
    if len(sentences) <= max_sentences:
        return text  # already short enough

    # Build word frequencies (ignoring stopwords).
    words = re.findall(r"[a-zA-Z']+", text.lower())
    freq = {}
    for w in words:
        if w in _STOPWORDS or len(w) <= 2:
            continue
        freq[w] = freq.get(w, 0) + 1
    if not freq:
        return " ".join(sentences[:max_sentences])

    top = max(freq.values())
    for w in freq:
        freq[w] /= top  # normalise 0..1

    # Score each sentence by the sum of its (normalised) word frequencies.
    scored = []
    for idx, sent in enumerate(sentences):
        s_words = re.findall(r"[a-zA-Z']+", sent.lower())
        if not s_words:
            continue
        score = sum(freq.get(w, 0) for w in s_words) / (len(s_words) ** 0.5)
        scored.append((score, idx, sent))

    # Pick the top-scoring sentences, then restore original order.
    scored.sort(key=lambda x: x[0], reverse=True)
    chosen = sorted(scored[:max_sentences], key=lambda x: x[1])
    summary = " ".join(s for _, _, s in chosen)
    reduction = round((1 - len(summary) / len(text)) * 100)
    return f"{summary}\n\n(Reduced the text by about {reduction}%.)"


# A small built-in knowledge base so factual Q&A works offline.
_KNOWLEDGE = {
    "capital of france": "The capital of France is Paris.",
    "capital of italy": "The capital of Italy is Rome.",
    "capital of japan": "The capital of Japan is Tokyo.",
    "capital of india": "The capital of India is New Delhi.",
    "capital of germany": "The capital of Germany is Berlin.",
    "capital of spain": "The capital of Spain is Madrid.",
    "capital of england": "The capital of England is London.",
    "capital of usa": "The capital of the United States is Washington, D.C.",
    "capital of the united states": "The capital of the United States is Washington, D.C.",
    "eiffel tower": (
        "The Eiffel Tower is a wrought-iron lattice tower in Paris, France, "
        "completed in 1889 for the World's Fair. It stands about 330 metres "
        "tall and is one of the most recognisable landmarks in the world."
    ),
    "speed of light": "The speed of light in a vacuum is about 299,792 kilometres per second.",
    "largest planet": "Jupiter is the largest planet in our Solar System.",
    "smallest planet": "Mercury is the smallest planet in our Solar System.",
    "python": (
        "Python is a popular high-level programming language known for its "
        "readable syntax. It is widely used for web development, data science, "
        "automation and artificial intelligence."
    ),
    "flask": (
        "Flask is a lightweight web framework for Python. It provides routing, "
        "request handling and the Jinja2 templating engine, making it ideal for "
        "small-to-medium web applications like this one."
    ),
    "prompt engineering": (
        "Prompt engineering is the practice of designing and refining the text "
        "instructions given to an AI model so that it produces the most useful, "
        "accurate and relevant responses."
    ),
}


def answer_offline(question):
    q = question.strip().lower()
    if not q:
        return "Please ask a question."

    # Direct / substring match against the knowledge base.
    q_clean = re.sub(r"[^a-z0-9 ]", "", q)
    for key, val in _KNOWLEDGE.items():
        if key in q_clean:
            return val

    # Keyword overlap fallback.
    q_words = set(w for w in q_clean.split() if w not in _STOPWORDS)
    best_key, best_overlap = None, 0
    for key in _KNOWLEDGE:
        overlap = len(q_words & set(key.split()))
        if overlap > best_overlap:
            best_key, best_overlap = key, overlap
    if best_key and best_overlap >= 1:
        return _KNOWLEDGE[best_key]

    return (
        "I don't have that fact in my offline knowledge base. "
        "Tip: configure an OpenAI API key (see the README) to answer any "
        "question, or try asking about capitals, the Eiffel Tower, Python, "
        "Flask, or prompt engineering."
    )


_STORY_TEMPLATES = [
    "Once upon a time, in a world shaped by {topic}, an unlikely hero set out on "
    "a journey. At first everything seemed impossible, but with courage and a "
    "little luck, they discovered that {topic} held a secret no one expected. "
    "In the end, the world was never quite the same again.",
    "The morning began quietly, until {topic} changed everything. What started "
    "as an ordinary day turned into an adventure full of wonder and danger. "
    "Through every challenge, our hero learned that even the smallest choice can "
    "spark the greatest change.",
]

_POEM_TEMPLATES = [
    "Beneath a sky of quiet grace,\n{topic} finds its gentle place.\n"
    "A whispered dream, a fleeting light,\nthat carries softly through the night.",
    "Oh {topic}, muse of heart and mind,\na fleeting truth we hope to find.\n"
    "In every line and every rhyme,\nyou echo through the halls of time.",
]


def creative_offline(topic):
    topic = topic.strip()
    if not topic:
        return "Please give me a theme or idea to write about."

    low = topic.lower()
    if "poem" in low or "poetry" in low:
        theme = re.sub(r"\b(a|an|the|poem|poetry|about|on|write|me)\b", " ", low)
        theme = re.sub(r"\s+", " ", theme).strip() or "the seasons"
        return random.choice(_POEM_TEMPLATES).format(topic=theme)
    if "idea" in low or "novel" in low or "concept" in low:
        return (
            f"Idea spark: A story built around “{topic}” — imagine a "
            "character who must confront this in a world where the ordinary "
            "rules no longer apply. The twist? What they seek turns out to be "
            "the very thing they were running from."
        )
    return random.choice(_STORY_TEMPLATES).format(topic=topic)


_ADVICE = {
    "study": [
        "Break study sessions into focused 25-minute blocks (the Pomodoro technique).",
        "Teach the material to someone else — explaining it reveals gaps.",
        "Test yourself with practice questions instead of only re-reading notes.",
        "Get enough sleep; memory consolidates while you rest.",
    ],
    "productivity": [
        "Start each day by choosing your single most important task.",
        "Turn off notifications during deep-work sessions.",
        "Use the two-minute rule: if it takes under two minutes, do it now.",
    ],
    "health": [
        "Stay hydrated and take short walking breaks every hour.",
        "Aim for consistent sleep and wake times, even on weekends.",
        "Add a little movement you enjoy — consistency beats intensity.",
    ],
    "coding": [
        "Write small, testable functions and name things clearly.",
        "Read error messages carefully — they usually tell you the fix.",
        "Commit often with meaningful messages so you can undo safely.",
    ],
}


def advice_offline(topic):
    topic = topic.strip().lower()
    if not topic:
        return "Please tell me what you'd like advice about."

    for key, tips in _ADVICE.items():
        if key in topic:
            body = "\n".join(f"{i}. {t}" for i, t in enumerate(tips, 1))
            return f"Here are some tips on {key}:\n{body}"

    # Generic structured advice.
    return (
        f"Here is some general advice on “{topic}”:\n"
        "1. Break the goal into small, clear steps.\n"
        "2. Focus on consistent progress rather than perfection.\n"
        "3. Review what works, adjust what doesn't, and keep going.\n\n"
        "(Configure an OpenAI API key for tailored, in-depth advice.)"
    )


# ---------------------------------------------------------------------------
# Public dispatch
# ---------------------------------------------------------------------------

_OFFLINE = {
    "qa": lambda text, **kw: answer_offline(text),
    "summarize": lambda text, **kw: summarize_offline(text),
    "creative": lambda text, **kw: creative_offline(text),
    "advice": lambda text, **kw: advice_offline(text),
}


def run(function_key, user_input, prompt_index=0):
    """
    Execute a function and return (response_text, prompt_used, mode).

    function_key : one of the keys in the prompt library (qa/summarize/...)
    user_input   : the raw text the user typed
    prompt_index : which of the three engineered prompts to use
    """
    fn = get_function(function_key)
    if not fn:
        raise ValueError(f"Unknown function: {function_key}")

    try:
        prompt_index = int(prompt_index)
    except (TypeError, ValueError):
        prompt_index = 0
    prompt_index = max(0, min(prompt_index, len(fn["prompts"]) - 1))

    prompt_template = fn["prompts"][prompt_index]["template"]
    engineered_prompt = prompt_template.format(input=user_input)

    # Prefer the real model when configured; fall back gracefully.
    if _openai_available():
        try:
            return _call_openai(engineered_prompt), engineered_prompt, "openai"
        except Exception as exc:  # network/key/quota issues -> offline fallback
            offline = _OFFLINE[function_key](user_input)
            note = (
                f"\n\n(Note: the AI API call failed [{exc.__class__.__name__}], "
                "so the built-in offline engine answered instead.)"
            )
            return offline + note, engineered_prompt, "offline-fallback"

    return _OFFLINE[function_key](user_input), engineered_prompt, "offline"

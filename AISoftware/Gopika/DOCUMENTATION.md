# AI Assistant Development — Project Report

**Course:** Prompt Engineering — Major Project
**Project Title:** Build Your Own AI Assistant
**Type:** Web-based application (Python · Flask · SQLite)

---

## 1. Project Overview

This project implements a **web-based AI Assistant** that performs a variety of
tasks based on user prompts. It was built to satisfy the Prompt Engineering major
project brief, *"AI Assistant Development,"* which asks students to design and
implement an assistant that showcases their ability to craft effective prompts and
to understand how different prompts drive different AI responses.

The assistant is delivered as a clean, responsive Flask web application. A key
design decision is that it runs in **two modes**:

- **Offline mode (default):** self-contained rule-based engines answer every
  request, so the project runs and can be graded with **no API key or internet**.
- **Live AI mode (optional):** when an `OPENAI_API_KEY` is configured, the same
  engineered prompts are sent to a real language model.

This makes the project both *robust for evaluation* and *production-ready for real AI*.

---

## 2. Features

The application implements every requirement from the project brief:

1. **At least three distinct functions** — four are provided:
   - ❓ **Answer Questions** — factual answers (e.g. *"What is the capital of France?"*)
   - 📝 **Summarize Text** — condenses an article to its key points
   - 🎨 **Generate Creative Content** — short stories, poems, and idea sparks
   - 💡 **Get Advice** — practical, structured tips on a topic

2. **Prompt Design** — for every function there are **three engineered prompts**
   that deliberately vary in **length, specificity, tone, style, and context**.
   All are browsable on the *Prompt Library* page, and the exact prompt used for
   any response can be revealed with one click.

3. **User Interaction** — a friendly web UI lets the user:
   - choose which function to run,
   - select which of the three prompt styles to use,
   - enter their query/text,
   - and view a clearly formatted response.

4. **Feedback Loop** — after each response the user is asked *"Was this helpful?
   👍 / 👎."* Feedback is stored in SQLite and aggregated into a **satisfaction
   rate**, so prompts can be refined based on real usage.

5. **Documentation** — this report plus an in-app *About* page and a `README.md`.

Additional features beyond the brief: an **analytics dashboard**, **interaction
history**, **input validation**, and **custom error pages**.

---

## 3. How the System Works

```
 User (browser)
      │  1. selects function + prompt style, submits input
      ▼
 Flask route  /assistant  (app.py)
      │  2. validates input (non-empty, ≤ 5000 chars)
      │  3. looks up the engineered prompt template
      ▼
 Engine (assistant/engine.py)
      │  4. fills the template with the user's text
      │  5a. OPENAI_API_KEY set?  → send prompt to the AI model
      │  5b. otherwise            → answer with the offline engine
      ▼
 SQLite (assistant.db)
      │  6. interaction is saved
      ▼
 Response rendered (Jinja2) → user can leave 👍/👎 feedback
```

### Prompt engineering in practice

Each function's three prompts are intentionally different. For **Answer Questions**:

| Prompt | Variation |
|--------|-----------|
| *Direct & Concise* | short, specific, 1–2 sentence factual answer |
| *Explain Like a Teacher* | longer, educational tone, adds context |
| *Three Key Facts* | structured list output |

This demonstrates how prompt wording changes the shape of the AI's response — the
central learning objective of the course.

### The offline engines (real algorithms)

- **Summarizer:** a genuine *extractive* summarizer. It tokenises the text, computes
  normalised word frequencies (ignoring stop-words), scores each sentence, and
  returns the top-ranked sentences in their original order — with a reduction %.
- **Q&A:** a built-in knowledge base with direct, substring, and keyword-overlap matching.
- **Creative:** theme-aware templates for stories, poems, and idea pitches.
- **Advice:** a curated, topic-matched tips database with a structured fallback.

---

## 4. Database Schema

The app uses **SQLite** with two tables, created automatically on first run:

```sql
CREATE TABLE interactions (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    function_key  TEXT    NOT NULL,   -- qa | summarize | creative | advice
    prompt_name   TEXT    NOT NULL,   -- which engineered prompt was used
    user_input    TEXT    NOT NULL,
    response      TEXT    NOT NULL,
    mode          TEXT    NOT NULL,   -- offline | openai | offline-fallback
    created_at    TEXT    NOT NULL
);

CREATE TABLE feedback (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    interaction_id INTEGER NOT NULL,  -- FK -> interactions.id
    helpful        INTEGER NOT NULL,  -- 1 = yes, 0 = no
    created_at     TEXT    NOT NULL,
    FOREIGN KEY (interaction_id) REFERENCES interactions (id)
);
```

The dashboard runs aggregate queries over these tables (counts per function,
satisfaction rate, most-used prompts).

---

## 5. Screenshots

> Replace these placeholders with your own screenshots before submitting.

| Page | Screenshot |
|------|-----------|
| Homepage | `[ screenshot: homepage ]` |
| Assistant (with a response) | `[ screenshot: assistant response + feedback ]` |
| Prompt Library | `[ screenshot: three prompts per function ]` |
| Analytics Dashboard | `[ screenshot: usage bars + satisfaction donut ]` |
| Interaction History | `[ screenshot: past interactions ]` |

*(To capture: run `python app.py`, open http://localhost:5000, and use your OS
screenshot tool.)*

---

## 6. Deployment Guide (Beginner-Friendly)

The project includes everything needed to deploy: `requirements.txt`, `Procfile`
(`web: gunicorn app:app`), and `runtime.txt`. Pick **one** platform below.

### Prerequisites (all platforms)
1. Put the project in a **GitHub repository** (create a repo, then
   `git init`, `git add .`, `git commit -m "AI Assistant"`, and push).
2. Set an environment variable **`SECRET_KEY`** to any long random string.
3. *(Optional)* set `OPENAI_API_KEY` and `OPENAI_MODEL` for live AI.

---

### Option A — Render  (recommended, free tier)

1. Go to **https://render.com** and sign up (log in with GitHub).
2. Click **New → Web Service** and connect your GitHub repo.
3. Fill in:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Under **Environment**, add:
   - `SECRET_KEY` = *your-random-string*
   - *(optional)* `OPENAI_API_KEY`, `OPENAI_MODEL`
5. Click **Create Web Service**. Render builds and gives you a public URL. ✅

---

### Option B — Railway

1. Go to **https://railway.app** and sign in with GitHub.
2. **New Project → Deploy from GitHub repo** and select your repo.
3. Railway auto-detects Python and the `Procfile`. If asked for a start command,
   use `gunicorn app:app`.
4. Open the **Variables** tab and add `SECRET_KEY` (and optionally the OpenAI vars).
5. Under **Settings → Networking**, click **Generate Domain** to get a public URL. ✅

---

### Option C — PythonAnywhere

1. Sign up at **https://www.pythonanywhere.com** (free "Beginner" account).
2. Open a **Bash console** and clone your repo:
   `git clone https://github.com/<you>/<repo>.git`
3. Create a virtualenv and install deps:
   ```
   mkvirtualenv --python=python3.10 aiassistant
   pip install -r <repo>/requirements.txt
   ```
4. Go to the **Web** tab → **Add a new web app** → **Manual configuration** → Python 3.10.
5. In **Code**, set:
   - **Source code:** the repo folder
   - **WSGI configuration file:** edit it to import your app:
     ```python
     import sys
     path = '/home/<you>/<repo>'
     if path not in sys.path:
         sys.path.append(path)
     from app import app as application
     ```
6. In the **Web** tab, add environment variables (`SECRET_KEY`, optional OpenAI keys)
   via the WSGI file or the *Environment variables* section, then click **Reload**. ✅

> Note: PythonAnywhere uses its own WSGI server, so `gunicorn`/`Procfile` are not
> used there — the WSGI file above replaces them.

---

## 7. Testing

Each function was tested with multiple prompts:

- **Q&A:** *"What is the capital of France?"* → *"The capital of France is Paris."*
- **Summarize:** a 6-sentence paragraph → 3 key sentences + ~47% reduction.
- **Creative:** *"a dragon and a princess"* → a short story; *"a poem about autumn"* → a poem.
- **Advice:** *"tips for studying effectively"* → a numbered list of study tips.
- **Validation:** empty input and >5000-char input are rejected with a friendly message.
- **Feedback:** 👍/👎 is recorded and reflected on the dashboard.
- **Routes:** all pages return `200`; unknown URLs return the custom `404`.

---

## 8. Future Enhancements

- **User accounts** so history and analytics are per-user and private.
- **Multiple AI providers** and support for local/open-source models.
- **Prompt A/B testing** that automatically favours prompts with higher 👍 rates.
- **Export** interactions and analytics to CSV/PDF.
- **Voice input** and **multi-language** support.

---

## 9. Conclusion

This project delivers a complete, working AI Assistant that fulfils every
requirement of the Prompt Engineering brief: four distinct functions, three
engineered prompts each, an interactive UI, a feedback loop, and clear
documentation. By separating the **prompt library** from the **engine**, the code
makes the prompt-engineering work explicit and easy to inspect — while the
offline/online dual mode ensures the app is both easy to demonstrate and ready
for real AI. The result is a professional, responsive web application that clearly
shows how thoughtful prompt design shapes an AI's responses.

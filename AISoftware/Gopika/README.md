# 🤖 AI Assistant Development

A **web-based AI Assistant** built with **Python + Flask** for the *Prompt Engineering* major project.
It performs four distinct functions driven by carefully **engineered prompts**, with a
**feedback loop**, an **analytics dashboard**, and full **interaction history**.

> Runs **fully offline out of the box** (no API key needed) using built-in engines,
> and **optionally upgrades to live AI** when an `OPENAI_API_KEY` is provided.

---

## 📁 Folder Structure

```
Gopika/
├── app.py                  # Flask application: routes, DB, error handling
├── assistant/
│   ├── __init__.py
│   ├── engine.py           # Core logic (offline engines + optional OpenAI)
│   └── prompts.py          # Prompt Library — 3 engineered prompts per function
├── templates/              # Jinja2 templates
│   ├── base.html           # Shared layout (nav bar + footer)
│   ├── index.html          # Homepage
│   ├── assistant.html      # Main interaction UI
│   ├── prompts.html        # Prompt Library page
│   ├── dashboard.html      # Analytics dashboard
│   ├── history.html        # Interaction history
│   ├── about.html          # Documentation page
│   ├── 404.html            # Error page
│   └── 500.html            # Error page
├── static/
│   ├── css/style.css       # Responsive modern styling (flexbox + grid)
│   └── js/main.js          # Mobile nav + character counter
├── requirements.txt        # Python dependencies
├── Procfile                # For gunicorn (Render / Railway / Heroku)
├── runtime.txt             # Python version pin
├── .env.example            # Environment variable template
├── .gitignore
├── README.md               # This file
└── DOCUMENTATION.md         # Full project report (college submission style)
```

The SQLite database (`assistant.db`) is created automatically on first run.

---

## ✨ Features

| Function | What it does | Offline engine |
|----------|--------------|----------------|
| ❓ Answer Questions | Factual answers | Built-in knowledge base + keyword matching |
| 📝 Summarize Text | Key points of an article | Real extractive summarizer (frequency scoring) |
| 🎨 Generate Creative Content | Stories, poems, ideas | Template-based generation |
| 💡 Get Advice | Practical tips | Curated advice database |

- **Prompt design** — 3 engineered prompts per function (varying length, tone, specificity).
- **User interaction** — choose a function, pick a prompt style, enter input, view the response.
- **Feedback loop** — “Was this helpful? 👍/👎”, stored in SQLite.
- **Analytics dashboard** — usage by function, satisfaction rate, top prompts.
- **History** — the last 100 interactions with their feedback.
- **Input validation & error handling** — empty/too-long input, 404/500 pages.

---

## 🚀 Run it locally

**1. (Optional) Create a virtual environment**

```bash
python -m venv venv
```

Activate it:
- Windows (PowerShell): `venv\Scripts\Activate.ps1`
- macOS/Linux: `source venv/bin/activate`

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Run the app**

```bash
python app.py
```

**4. Open** http://localhost:5000 in your browser. 🎉

That's it — the assistant works immediately with its offline engine.

### (Optional) Enable live AI

Copy `.env.example` to `.env`, add your key, and install the OpenAI package:

```bash
pip install openai
```

```
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
```

The app auto-detects the key and switches to live AI — no code changes needed.
(On Windows PowerShell you can also set it for one session with
`$env:OPENAI_API_KEY="sk-..."` before `python app.py`.)

---

## 🌐 Deployment

See **DOCUMENTATION.md** for beginner-friendly, step-by-step deployment guides for
**Render**, **Railway**, and **PythonAnywhere**.

---

## 🧪 Tech Stack

- **Frontend:** HTML5, CSS3 (flexbox/grid, responsive), vanilla JS
- **Backend:** Python, Flask, Jinja2
- **Database:** SQLite
- **Server:** Gunicorn (production)

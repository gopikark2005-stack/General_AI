"""
AI Assistant Development — Flask Web Application
================================================
Major project for Prompt Engineering.

A web-based AI Assistant that can:
  1. Answer factual questions
  2. Summarize text
  3. Generate creative content (stories / poems / ideas)
  4. Give practical advice

Features required by the project brief and implemented here:
  * User interaction UI (choose a function, enter input, view the response)
  * Prompt design — three engineered prompts per function (see assistant/prompts.py)
  * Feedback loop — "Was this helpful? yes/no" stored in SQLite
  * Documentation, analytics dashboard, and interaction history
  * Input validation and error handling
"""

import os
import sqlite3
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    g,
    abort,
)

# Load variables from a local .env file if python-dotenv is installed.
# This lets you keep your OPENAI_API_KEY in .env instead of the shell.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from assistant.engine import run as run_assistant, _openai_available
from assistant.prompts import PROMPT_LIBRARY, get_function

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "assistant.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
app.config["DATABASE"] = DATABASE
MAX_INPUT_LEN = 5000


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create tables if they do not exist."""
    db = sqlite3.connect(app.config["DATABASE"])
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS interactions (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            function_key  TEXT    NOT NULL,
            prompt_name   TEXT    NOT NULL,
            user_input    TEXT    NOT NULL,
            response      TEXT    NOT NULL,
            mode          TEXT    NOT NULL,
            created_at    TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS feedback (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            interaction_id INTEGER NOT NULL,
            helpful        INTEGER NOT NULL,   -- 1 = yes, 0 = no
            created_at     TEXT    NOT NULL,
            FOREIGN KEY (interaction_id) REFERENCES interactions (id)
        );
        """
    )
    db.commit()
    db.close()


# Ensure the database exists as soon as the module is imported (works with
# gunicorn in production as well as `flask run` / `python app.py` locally).
init_db()


# ---------------------------------------------------------------------------
# Template context
# ---------------------------------------------------------------------------

@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.now().year,
        "ai_mode": "AI API" if _openai_available() else "Offline engine",
        "nav_functions": PROMPT_LIBRARY,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html", library=PROMPT_LIBRARY)


@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    # Default selected function (via query string or POST).
    selected = request.values.get("function", "qa")
    if selected not in PROMPT_LIBRARY:
        selected = "qa"

    result = None
    user_input = ""
    prompt_index = int(request.values.get("prompt_index", 0) or 0)

    if request.method == "POST":
        user_input = (request.form.get("user_input") or "").strip()

        # ---- Input validation -------------------------------------------
        if not user_input:
            flash("Please enter some text before submitting.", "error")
        elif len(user_input) > MAX_INPUT_LEN:
            flash(
                f"Input is too long ({len(user_input)} characters). "
                f"Please keep it under {MAX_INPUT_LEN} characters.",
                "error",
            )
        else:
            try:
                fn = get_function(selected)
                response, engineered_prompt, mode = run_assistant(
                    selected, user_input, prompt_index
                )
                prompt_name = fn["prompts"][prompt_index]["name"]

                # Persist the interaction.
                db = get_db()
                cur = db.execute(
                    """INSERT INTO interactions
                       (function_key, prompt_name, user_input, response, mode, created_at)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        selected,
                        prompt_name,
                        user_input,
                        response,
                        mode,
                        datetime.now().isoformat(timespec="seconds"),
                    ),
                )
                db.commit()

                result = {
                    "id": cur.lastrowid,
                    "response": response,
                    "engineered_prompt": engineered_prompt,
                    "prompt_name": prompt_name,
                    "mode": mode,
                    "function_label": fn["label"],
                }
            except Exception as exc:  # defensive: never 500 on a bad prompt
                app.logger.exception("Assistant run failed")
                flash(f"Something went wrong while processing: {exc}", "error")

    return render_template(
        "assistant.html",
        library=PROMPT_LIBRARY,
        selected=selected,
        selected_fn=PROMPT_LIBRARY[selected],
        prompt_index=prompt_index,
        user_input=user_input,
        result=result,
    )


@app.route("/feedback", methods=["POST"])
def feedback():
    interaction_id = request.form.get("interaction_id")
    helpful = request.form.get("helpful")

    if not interaction_id or helpful not in ("1", "0"):
        flash("Invalid feedback submission.", "error")
        return redirect(url_for("assistant"))

    db = get_db()
    row = db.execute(
        "SELECT id FROM interactions WHERE id = ?", (interaction_id,)
    ).fetchone()
    if row is None:
        flash("Could not find that interaction.", "error")
        return redirect(url_for("assistant"))

    db.execute(
        "INSERT INTO feedback (interaction_id, helpful, created_at) VALUES (?, ?, ?)",
        (interaction_id, int(helpful), datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()
    flash("Thanks for your feedback! 🙏", "success")
    return redirect(url_for("history"))


@app.route("/prompts")
def prompts():
    return render_template("prompts.html", library=PROMPT_LIBRARY)


@app.route("/history")
def history():
    db = get_db()
    rows = db.execute(
        """
        SELECT i.*,
               (SELECT helpful FROM feedback f
                WHERE f.interaction_id = i.id
                ORDER BY f.id DESC LIMIT 1) AS helpful
        FROM interactions i
        ORDER BY i.id DESC
        LIMIT 100
        """
    ).fetchall()
    return render_template("history.html", rows=rows)


@app.route("/dashboard")
def dashboard():
    db = get_db()

    total = db.execute("SELECT COUNT(*) c FROM interactions").fetchone()["c"]

    per_function = db.execute(
        """SELECT function_key, COUNT(*) c
           FROM interactions GROUP BY function_key ORDER BY c DESC"""
    ).fetchall()

    fb = db.execute(
        """SELECT
             SUM(CASE WHEN helpful = 1 THEN 1 ELSE 0 END) AS yes,
             SUM(CASE WHEN helpful = 0 THEN 1 ELSE 0 END) AS no,
             COUNT(*) AS total
           FROM feedback"""
    ).fetchone()

    prompt_usage = db.execute(
        """SELECT prompt_name, COUNT(*) c
           FROM interactions GROUP BY prompt_name ORDER BY c DESC LIMIT 10"""
    ).fetchall()

    yes = fb["yes"] or 0
    no = fb["no"] or 0
    fb_total = fb["total"] or 0
    satisfaction = round((yes / fb_total) * 100) if fb_total else None

    # Attach human labels + percentage to the per-function counts.
    func_stats = []
    for r in per_function:
        label = PROMPT_LIBRARY.get(r["function_key"], {}).get(
            "label", r["function_key"]
        )
        pct = round((r["c"] / total) * 100) if total else 0
        func_stats.append(
            {"label": label, "count": r["c"], "pct": pct,
             "icon": PROMPT_LIBRARY.get(r["function_key"], {}).get("icon", "•")}
        )

    return render_template(
        "dashboard.html",
        total=total,
        func_stats=func_stats,
        yes=yes,
        no=no,
        fb_total=fb_total,
        satisfaction=satisfaction,
        prompt_usage=prompt_usage,
    )


@app.route("/about")
def about():
    return render_template("about.html")


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)

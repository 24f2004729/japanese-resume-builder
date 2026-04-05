"""
Japanese Resume Builder — Main Flask Application
================================================
Run with:  python app.py
Visit:     http://localhost:5000
"""

import os, json, uuid, tempfile
from flask import (Flask, render_template, request,
                   redirect, url_for, session, jsonify, send_file)
from dotenv import load_dotenv

from utils.ai_processor  import process_resume_with_ai
from utils.pdf_generator import generate_pdf

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "sakura-dev-secret-key-change-in-prod")

# ── How many form steps we have ──────────────────────────────────────────────
TOTAL_STEPS = 5

# ════════════════════════════════════════════════════════════════════════════
#  ROUTES
# ════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    """Landing / home page."""
    session.clear()
    return render_template("index.html")


@app.route("/build", methods=["GET"])
def build_start():
    """Kick off the multi-step form — always start at step 1."""
    session["form_data"] = {}
    session["step"]      = 1
    return redirect(url_for("build_step", step=1))


@app.route("/build/step/<int:step>", methods=["GET", "POST"])
def build_step(step):
    """Render or process a single form step."""

    if step < 1 or step > TOTAL_STEPS:
        return redirect(url_for("build_step", step=1))

    if request.method == "POST":
        # Merge submitted data into session
        form_data = session.get("form_data", {})
        form_data.update(request.form.to_dict(flat=False))
        # Flatten single-value lists so templates stay simple
        for k, v in form_data.items():
            if isinstance(v, list) and len(v) == 1:
                form_data[k] = v[0]
        session["form_data"] = form_data
        session["step"]      = step

        next_step = step + 1
        if next_step > TOTAL_STEPS:
            return redirect(url_for("processing"))
        return redirect(url_for("build_step", step=next_step))

    # GET → show the form
    form_data = session.get("form_data", {})
    return render_template(
        "form.html",
        step=step,
        total=TOTAL_STEPS,
        form_data=form_data,
    )


@app.route("/processing")
def processing():
    """Show a 'please wait' page; JS will POST to /run-ai then redirect."""
    return render_template("processing.html")


@app.route("/run-ai", methods=["POST"])
def run_ai():
    """
    Called by the processing page via fetch().
    Runs the AI pipeline and stores results in session.
    Returns JSON {ok: true} or {ok: false, error: '...'}.
    """
    form_data = session.get("form_data", {})
    if not form_data:
        return jsonify(ok=False, error="No form data found. Please start again.")

    try:
        result = process_resume_with_ai(form_data)
        session["resume_result"] = result
        return jsonify(ok=True)
    except Exception as e:
        return jsonify(ok=False, error=str(e))


@app.route("/preview")
def preview():
    """Show the bilingual (EN + JP) resume preview."""
    result = session.get("resume_result")
    if not result:
        return redirect(url_for("index"))
    return render_template("preview.html", result=result)


@app.route("/download-pdf")
def download_pdf():
    """Generate and stream the PDF to the browser."""
    result = session.get("resume_result")
    if not result:
        return redirect(url_for("index"))

    pdf_bytes = generate_pdf(result)

    # Write to a temp file so send_file works cross-platform
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp.write(pdf_bytes)
    tmp.close()

    candidate = result.get("personal_en", {}).get("name", "resume").replace(" ", "_")
    filename  = f"{candidate}_rirekisho.pdf"

    return send_file(tmp.name, as_attachment=True,
                     download_name=filename, mimetype="application/pdf")


@app.route("/restart")
def restart():
    session.clear()
    return redirect(url_for("index"))


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(debug=True, port=port)

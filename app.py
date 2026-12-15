import os
import uuid
import json
import time
import io
from pathlib import Path
from agents.conversational_agent import ConversationalAgent
from google import genai
from services.retrieval_service import RetrievalService
from flask import (
    Flask,
    jsonify,
    request,
    render_template,
    redirect,
    url_for,
    send_file
)

from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from sqlalchemy import text

# Database and models
from database import db, get_database_url
from models import AnalysisJob, ChatMessage


# Services
from services.report_service import generate_dashboard_data
from services.inspection_storage_service import save_inspection_results
from services.pdf_report_service import generate_pdf_report

# Agents
from agents.pr_summary_agent import PRSummaryAgent

# Orchestrator
from orchestration.orchestrator import InspectionOrchestrator


# -----------------------------------------
# LOAD ENVIRONMENT VARIABLES
# -----------------------------------------

load_dotenv()


# -----------------------------------------
# INITIALIZE FLASK APPLICATION
# -----------------------------------------

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = get_database_url()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

app.config["GEMINI_API_KEY"] = (
    os.getenv("GEMINI_API_KEY")
    or os.getenv("gemini_api_key")
)

app.config["GEMINI_MODEL"] = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

db.init_app(app)

# Existing Gemini LLM and ChromaDB knowledge base
class GeminiLLM:

    def __init__(self, api_key, model):
        self.model = model
        self.client = genai.Client(api_key=api_key) if api_key else None

    def invoke(self, prompt):
        if self.client is None:
            raise RuntimeError(
                "Gemini API key is missing. Set GEMINI_API_KEY in .env."
            )

        last_error = None
        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                break
            except Exception as error:
                last_error = error
                error_text = str(error).lower()
                if "503" not in error_text and "unavailable" not in error_text:
                    raise
                if attempt < 2:
                    time.sleep(2 ** attempt)
        else:
            raise last_error

        return type("GeminiResponse", (), {
            "text": response.text or "",
            "content": response.text or ""
        })()


llm = GeminiLLM(
    api_key=app.config["GEMINI_API_KEY"],
    model=app.config["GEMINI_MODEL"]
)
retriever = RetrievalService()

# Conversational RAG assistant
conversational_agent = ConversationalAgent(
    llm=llm,
    retriever=retriever
)
# -----------------------------------------
# INITIALIZE AGENTS
# -----------------------------------------

orchestrator = InspectionOrchestrator()

pr_summary_agent = PRSummaryAgent()


# -----------------------------------------
# SUPPORTED FILE EXTENSIONS
# -----------------------------------------

ALLOWED_EXTENSIONS = {
    ".py": "python",
    ".java": "java"
}


# -----------------------------------------
# UPLOAD FOLDER
# -----------------------------------------

UPLOAD_FOLDER = Path(__file__).resolve().parent / "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -----------------------------------------
# CREATE DATABASE TABLES AND COLUMNS
# -----------------------------------------

with app.app_context():

    db.create_all()

    with db.engine.begin() as connection:

        connection.execute(
            text(
                """
                ALTER TABLE analysis_jobs
                ADD COLUMN IF NOT EXISTS status
                VARCHAR(30) DEFAULT 'completed'
                """
            )
        )

        connection.execute(
            text(
                """
                ALTER TABLE analysis_jobs
                ADD COLUMN IF NOT EXISTS pr_summary TEXT
                """
            )
        )

        connection.execute(
            text(
                """
                ALTER TABLE analysis_jobs
                ADD COLUMN IF NOT EXISTS source_code TEXT
                """
            )
        )


# -----------------------------------------
# HELPER: FORMAT PR SUMMARY
# -----------------------------------------

def format_pr_summary(summary):

    if isinstance(summary, (dict, list)):
        return json.dumps(
            summary,
            indent=4,
            ensure_ascii=False
        )

    if summary is None:
        return ""

    return str(summary)


# -----------------------------------------
# HOME PAGE
# -----------------------------------------

@app.route("/")
def home():
    data = {
        "status": "Ready",
        "message": "Upload your Python or Java code for security analysis."
    }

    return render_template(
        "submit_code.html",
        data=data
    )


# -----------------------------------------
# SUBMIT AND INSPECT CODE
# -----------------------------------------

@app.route("/submit-code", methods=["POST"])
def submit_code():

    try:

        uploaded_file = request.files.get("file")

        source_code = request.form.get(
            "source_code",
            ""
        )

        selected_language = request.form.get(
            "language",
            ""
        ).lower().strip()

        file_path = None
        file_name = None
        language = None

        # =================================
        # OPTION 1: UPLOAD SOURCE FILE
        # =================================

        if uploaded_file and uploaded_file.filename:

            original_name = secure_filename(
                uploaded_file.filename
            )

            extension = os.path.splitext(
                original_name
            )[1].lower()

            if extension not in ALLOWED_EXTENSIONS:

                return (
                    "Only Python (.py) and Java (.java) files are supported.",
                    400
                )

            language = ALLOWED_EXTENSIONS[extension]

            if selected_language and selected_language != language:

                return (
                    "Selected language does not match the uploaded file.",
                    400
                )

            unique_name = (
                str(uuid.uuid4())
                + "_"
                + original_name
            )

            upload_path = UPLOAD_FOLDER / unique_name
            file_path = str(upload_path)

            uploaded_file.save(upload_path)

            file_name = original_name

        # =================================
        # OPTION 2: PASTE SOURCE CODE
        # =================================

        elif source_code.strip():

            if selected_language not in ["python", "java"]:

                return (
                    "Please select Python or Java.",
                    400
                )

            language = selected_language

            extension = (
                ".py"
                if language == "python"
                else ".java"
            )

            unique_name = (
                "pasted_"
                + str(uuid.uuid4())
                + extension
            )

            pasted_path = UPLOAD_FOLDER / unique_name
            file_path = str(pasted_path)

            with open(
                pasted_path,
                "w",
                encoding="utf-8"
            ) as source_file:

                source_file.write(source_code)

            file_name = unique_name

        else:

            return (
                "Please paste your code or upload a source file.",
                400
            )

        # =================================
        # RUN CODE INSPECTION
        # =================================

        result = orchestrator.inspect(
            file_path=file_path,
            language=language
        )

        if result.get("status") not in ["success", "partial"]:

            return (
                "Code inspection could not be completed.",
                500
            )

        findings = result.get(
            "findings",
            []
        )

        findings_with_remediation = result.get(
            "findings_with_remediation",
            findings
        )

        # =================================
        # SAVE INSPECTION FINDINGS
        # =================================

        storage_result = save_inspection_results(
            file_name=file_name,
            language=language,
            findings=findings_with_remediation,
            source_code=(
                source_code
                if source_code.strip()
                else (
                    open(file_path, "r", encoding="utf-8").read()
                    if file_path
                    else ""
                )
            )
        )

        if storage_result.get("status") != "success":

            return (
                "Could not save inspection results: "
                + storage_result.get(
                    "message",
                    "Unknown database error"
                ),
                500
            )

        job_id = storage_result["job_id"]

        try:
            findings_with_remediation = result.get(
                "findings_with_remediation",
                findings
            )

            summary = pr_summary_agent.generate_summary(
                findings_with_remediation
            )

            formatted_summary = json.dumps(
                summary,
                indent=4,
                ensure_ascii=False
            )

            job = db.session.get(AnalysisJob, job_id)
            if job:
                job.pr_summary = formatted_summary
                db.session.commit()

            app.logger.info(
                "PR Summary saved for job ID: %s",
                job_id
            )
        except Exception as summary_error:
            db.session.rollback()
            app.logger.exception(
                "PR Summary generation failed: %s",
                summary_error
            )

        # =================================
        # REDIRECT TO DASHBOARD
        # =================================

        return redirect(
            url_for(
                "dashboard",
                job_id=job_id
            )
        )

    except Exception as error:

        db.session.rollback()

        app.logger.exception(
            "Code submission failed"
        )

        return (
            "An error occurred during code inspection: "
            + str(error),
            500
        )


# -----------------------------------------
# DEVELOPER DASHBOARD
# -----------------------------------------

@app.route("/dashboard/<int:job_id>")
def dashboard(job_id):

    data = generate_dashboard_data(job_id)

    if data is None:
        return "Inspection report not found", 404

    job = db.session.get(
        AnalysisJob,
        job_id
    )

    pr_summary = {}

    if job and job.pr_summary:
        try:
            pr_summary = json.loads(job.pr_summary)
        except (json.JSONDecodeError, TypeError):
            pr_summary = {}

    return render_template(
        "dashboard.html",
        data=data,
        pr_summary=pr_summary
    )

# -----------------------------------------
# FINDINGS PAGE
# -----------------------------------------

@app.route("/findings/<int:job_id>")
def findings_page(job_id):

    data = generate_dashboard_data(job_id)

    if data is None:

        return "Inspection report not found", 404

    job = db.session.get(
        AnalysisJob,
        job_id
    )

    pr_summary = (
        job.pr_summary
        if job and job.pr_summary
        else "PR Summary is not available."
    )

    return render_template(
        "findings.html",
        data=data,
        pr_summary=pr_summary
    )



@app.route("/chat")
@app.route("/chat/<int:job_id>")
def chat_page(job_id=None):
    return render_template("chat.html", job_id=job_id)


@app.route("/api/chat", methods=["POST"])
def chat_api():

    try:
        data = request.get_json(silent=True) or {}

        question = str(data.get("question", "")).strip()

        if not question:
            return jsonify({
                "error": "Question is required."
            }), 400

        if len(question) > 5000:
            return jsonify({
                "error": "Question is too long. Maximum 5000 characters."
            }), 400

        job_id = data.get("job_id")

        source_code = ""

        if job_id:
            job = db.session.get(AnalysisJob, job_id)
            if job and job.source_code:
                source_code = job.source_code

        result = conversational_agent.ask_question(question, source_code)

        if isinstance(result, dict):
            response_body = {
                "answer": result.get("answer", ""),
                "sources": result.get("sources", [])
            }

            if job_id:
                db.session.add(ChatMessage(
                    job_id=int(job_id),
                    role="question",
                    content=question
                ))
                db.session.add(ChatMessage(
                    job_id=int(job_id),
                    role="assistant",
                    content=response_body["answer"]
                ))
                db.session.commit()

            if result.get("error"):
                response_body["error"] = result["error"]
                return jsonify(response_body), 503
            return jsonify(response_body), 200

        if job_id:
            db.session.add(ChatMessage(job_id=int(job_id), role="question", content=question))
            db.session.add(ChatMessage(job_id=int(job_id), role="assistant", content=str(result)))
            db.session.commit()

        return jsonify({
            "answer": str(result),
            "sources": []
        }), 200

    except Exception:
        db.session.rollback()
        app.logger.exception("Chat API error")
        return jsonify({
            "error": "Unable to process your question. Please try again."
        }), 500


@app.route("/api/chat/history/<int:job_id>")
def chat_history(job_id):
    messages = ChatMessage.query.filter_by(job_id=job_id).order_by(ChatMessage.id.asc()).all()
    return jsonify({
        "messages": [
            {"role": message.role, "content": message.content}
            for message in messages
        ]
    })


@app.route("/dashboard/<int:job_id>/pdf")
def download_dashboard_pdf(job_id):
    data = generate_dashboard_data(job_id)

    if data is None:
        return "Inspection report not found", 404

    messages = ChatMessage.query.filter_by(job_id=job_id).order_by(ChatMessage.id.asc()).all()
    pdf_bytes = generate_pdf_report(data, messages)

    return send_file(
        io.BytesIO(pdf_bytes),
        as_attachment=True,
        download_name="codeshield_inspection_report_{}.pdf".format(job_id),
        mimetype="application/pdf"
    )

# -----------------------------------------
# RUN APPLICATION
# -----------------------------------------

if __name__ == "__main__":

    app.run(
        debug=os.getenv("FLASK_DEBUG", "false").strip().lower()
        in {"1", "true", "yes"}
    )
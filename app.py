
import os
import uuid

from flask import (
    Flask,
    request,
    render_template,
    redirect,
    url_for
)

from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from sqlalchemy import text

from database import db, get_database_url
from models import AnalysisJob, InspectionFinding

from orchestration.orchestrator import InspectionOrchestrator
from services.inspection_storage_service import (
    save_inspection_results
)


# Load environment variables.
load_dotenv()


# Initialize Flask.
app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = get_database_url()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

db.init_app(app)


# Initialize the orchestrator.
orchestrator = InspectionOrchestrator()


# Supported file extensions.
ALLOWED_EXTENSIONS = {
    ".py": "python",
    ".java": "java"
}


# Create upload folder.
UPLOAD_FOLDER = os.path.join(
    app.root_path,
    "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Create database tables.
with app.app_context():
    db.create_all()
    with db.engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE analysis_jobs "
                "ADD COLUMN IF NOT EXISTS status "
                "VARCHAR(30) DEFAULT 'completed'"
            )
        )


@app.route("/")
def home():

    return render_template("submit_code.html")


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

        # ---------------------------------
        # OPTION 1: Uploaded source file
        # ---------------------------------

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

            # Check selected language against file extension.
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

            file_path = os.path.join(
                UPLOAD_FOLDER,
                unique_name
            )

            uploaded_file.save(file_path)

            file_name = original_name

        # ---------------------------------
        # OPTION 2: Pasted source code
        # ---------------------------------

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

            file_path = os.path.join(
                UPLOAD_FOLDER,
                unique_name
            )

            with open(
                file_path,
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

        # ---------------------------------
        # RUN CODE INSPECTION
        # ---------------------------------

        result = orchestrator.inspect(
            file_path=file_path,
            language=language
        )

        if result.get("status") != "success":

            return (
                "Code inspection could not be completed.",
                500
            )

        findings = result.get("findings", [])

        # ---------------------------------
        # SAVE RESULTS IN POSTGRESQL
        # ---------------------------------

        storage_result = save_inspection_results(
            file_name=file_name,
            language=language,
            findings=findings
        )

        if storage_result.get("status") != "success":

            return (
                "Could not save inspection results: "
                + storage_result.get("message", "Unknown database error"),
                500
            )

        job_id = storage_result["job_id"]

        # ---------------------------------
        # REDIRECT TO SECOND DASHBOARD
        # ---------------------------------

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


@app.route("/dashboard/<int:job_id>")
def dashboard(job_id):

    # Retrieve the analysis job from PostgreSQL.
    job = AnalysisJob.query.get_or_404(job_id)

    # Retrieve findings belonging to this job only.
    database_findings = (
        InspectionFinding.query
        .filter_by(job_id=job_id)
        .order_by(InspectionFinding.id.asc())
        .all()
    )

    findings = []

    code_quality_issues = 0
    security_vulnerabilities = 0

    severity_summary = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }

    # Convert database records into dashboard data.
    for finding in database_findings:

        agent_name = finding.agent_name or "Unknown Agent"

        agent_lower = agent_name.lower()

        # Identify the parent agent.
        if "security" in agent_lower:

            security_vulnerabilities += 1

        else:

            code_quality_issues += 1

        # Count severity.
        severity = (
            finding.severity or "Unknown"
        ).lower()

        if severity in severity_summary:
            severity_summary[severity] += 1

        findings.append({

            "agent": agent_name,

            "file": finding.file_name,

            "line": finding.line_number,

            "issue": finding.issue_type,

            "severity": finding.severity,

            "description": finding.description,

            "recommended_correction": finding.recommendation,

            "owasp_category": finding.owasp_category

        })

    # Prepare the report for dashboard.html.
    report = {

        "job_id": job.id,

        "file_name": job.file_name,

        "language": job.language,

        "status": job.status,

        "total_issues": len(findings),

        "code_quality_issues": code_quality_issues,

        "security_vulnerabilities": security_vulnerabilities,

        "severity_summary": severity_summary,

        "findings": findings

    }

    return render_template(
        "dashboard.html",
        report=report
    )


if __name__ == "__main__":

    app.run(
        debug=True
    )

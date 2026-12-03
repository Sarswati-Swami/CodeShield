
from datetime import datetime, timezone

from database import db
from models import AnalysisJob, InspectionFinding


def save_inspection_results(file_name, language, findings):

    try:
        # Create a new analysis job.
        job = AnalysisJob(
            file_name=file_name,
            language=language,
            status="completed"
        )

        db.session.add(job)

        # Generate the job ID before saving findings.
        db.session.flush()

        job_id = job.id

        saved_count = 0

        # Save every finding.
        for finding in findings:

            agent_name = (
                finding.get("agent")
                or "Unknown Agent"
            )

            issue_type = (
                finding.get("issue")
                or finding.get("issue_type")
                or finding.get("vulnerability")
                or finding.get("type")
                or finding.get("cwe")
                or "Unknown Issue"
            )

            description = (
                finding.get("explanation")
                or finding.get("description")
                or finding.get("message")
                or ""
            )

            recommendation = (
                finding.get("recommended_correction")
                or finding.get("recommendation")
                or finding.get("fix")
                or ""
            )

            finding_file = (
                finding.get("file")
                or finding.get("file_name")
                or finding.get("path")
                or file_name
            )

            line_number = finding.get("line")

            if line_number is None:
                line_number = finding.get("line_number")

            if line_number is not None:
                try:
                    line_number = int(line_number)
                except (ValueError, TypeError):
                    line_number = None

            owasp_category = (
                finding.get("owasp_category")
                or finding.get("owasp")
                or finding.get("cwe")
            )

            record = InspectionFinding(
                job_id=job_id,
                agent_name=agent_name,
                issue_type=str(issue_type),
                severity=str(
                    finding.get("severity", "Unknown")
                ),
                file_name=str(finding_file),
                line_number=line_number,
                description=str(description),
                recommendation=str(recommendation),
                owasp_category=(
                    str(owasp_category)
                    if owasp_category is not None
                    else None
                ),
                analysis_timestamp=datetime.now(timezone.utc)
            )

            db.session.add(record)
            saved_count += 1

        # Save the job and all its findings together.
        db.session.commit()

        return {
            "status": "success",
            "job_id": job_id,
            "saved_findings": saved_count
        }

    except Exception as error:

        db.session.rollback()

        print("Database storage error:", error)

        return {
            "status": "error",
            "message": str(error)
        }

import json
import logging
from datetime import datetime, timezone

from database import db
from models import (
    AnalysisJob,
    InspectionFinding,
    RemediationResult
)

logger = logging.getLogger(__name__)


def save_inspection_results(file_name, language, findings, source_code=""):
    """
    Save an analysis job and all findings, including remediation
    details, in PostgreSQL.
    """

    try:
        job = AnalysisJob(
            file_name=file_name,
            language=language,
            status="completed",
            source_code=source_code or None
        )

        db.session.add(job)
        db.session.flush()

        job_id = job.id
        saved_count = 0

        for finding in findings:

            if not isinstance(finding, dict):
                logger.warning("Skipping invalid finding: %s", finding)
                continue

            # Basic finding information
            agent_name = (
                finding.get("agent_name")
                or finding.get("agent")
                or "Unknown Agent"
            )

            issue_type = (
                finding.get("issue_type")
                or finding.get("issue")
                or finding.get("vulnerability")
                or finding.get("type")
                or finding.get("cwe")
                or "Unknown Issue"
            )

            description = (
                finding.get("description")
                or finding.get("vulnerability_description")
                or finding.get("explanation")
                or finding.get("message")
                or ""
            )

            # Remediation Agent uses recommended_solution
            recommendation = (
                finding.get("recommendation")
                or finding.get("recommended_solution")
                or finding.get("recommended_correction")
                or finding.get("fix")
                or ""
            )

            finding_file = (
                finding.get("file_name")
                or finding.get("file")
                or finding.get("path")
                or file_name
            )

            line_number = (
                finding.get("line_number")
                if finding.get("line_number") is not None
                else finding.get("line")
            )

            try:
                line_number = (
                    int(line_number)
                    if line_number is not None
                    else None
                )
            except (ValueError, TypeError):
                line_number = None

            owasp_category = (
                finding.get("owasp_category")
                or finding.get("owasp_reference")
                or finding.get("owasp")
                or finding.get("cwe")
            )

            # Remediation Agent output can be flat or nested.
            remediation = finding.get("remediation")
            if not isinstance(remediation, dict):
                remediation = {}

            root_cause = (
                finding.get("root_cause")
                or remediation.get("root_cause")
            )
            corrected_code = (
                finding.get("corrected_code")
                or finding.get("recommended_code")
                or remediation.get("corrected_code")
            )
            correction_explanation = (
                finding.get("correction_explanation")
                or finding.get("remediation_description")
                or finding.get("explanation")
                or remediation.get("correction_explanation")
            )
            best_practices = (
                finding.get("best_practices")
                or remediation.get("best_practices")
                or []
            )

            if isinstance(best_practices, (list, dict)):
                best_practices = json.dumps(
                    best_practices,
                    ensure_ascii=False
                )

            recommended_solution = (
                finding.get("recommendation")
                or finding.get("recommended_solution")
                or remediation.get("recommended_solution")
                or ""
            )

            remediation_status = (
                finding.get("remediation_status")
                or remediation.get("status")
                or "completed"
            )

            # Create the basic finding record.
            record = InspectionFinding(
                job_id=job_id,
                agent_name=str(agent_name),
                issue_type=str(issue_type),
                severity=str(finding.get("severity") or "Unknown"),
                file_name=str(finding_file),
                line_number=line_number,
                description=str(description),
                recommendation=str(recommended_solution),
                owasp_category=(
                    str(owasp_category)
                    if owasp_category is not None
                    else None
                ),
                analysis_timestamp=datetime.now(timezone.utc)
            )

            db.session.add(record)
            db.session.flush()

            # Store remediation separately in remediation_results.
            remediation_record = RemediationResult(
                finding_id=record.id,
                finding_name=str(issue_type),
                root_cause=root_cause,
                vulnerability_description=(
                    finding.get("vulnerability_description")
                    or remediation.get("vulnerability_description")
                    or description
                ),
                recommended_solution=str(recommended_solution),
                corrected_code=corrected_code,
                correction_explanation=correction_explanation,
                best_practices=(
                    json.loads(best_practices)
                    if isinstance(best_practices, str)
                    else best_practices
                ),
                owasp_reference=(
                    str(owasp_category)
                    if owasp_category is not None
                    else None
                ),
                status=remediation_status
            )

            db.session.add(remediation_record)
            saved_count += 1

        db.session.commit()

        logger.info(
            "Saved analysis job %s with %s findings",
            job_id,
            saved_count
        )

        return {
            "status": "success",
            "job_id": job_id,
            "saved_findings": saved_count
        }

    except Exception as error:
        db.session.rollback()
        logger.exception("Database storage error")

        return {
            "status": "error",
            "message": str(error)
        }
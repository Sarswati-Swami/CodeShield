import json

from database import db
from models import AnalysisJob, InspectionFinding
from orchestration.result_merger import (
    deduplicate_findings,
    is_visible_finding
)


SEVERITY_PENALTIES = {
    "critical": 15,
    "high": 10,
    "medium": 5,
    "low": 2
}


def get_finding_category(finding):
    """
    Classify findings using the agent that detected them.
    """
    agent = (finding.agent_name or "").lower()

    if "security" in agent or "vulnerability" in agent:
        return "Security"

    return "Code Quality"


def get_remediation_value(finding, field_name, default=None):
    """Read remediation values without changing database records."""

    remediation = getattr(finding, "remediation", None)

    if remediation is not None:
        value = getattr(remediation, field_name, None)
        if value not in (None, ""):
            return value

    nested = getattr(finding, "_dashboard_remediation", None)
    if isinstance(nested, dict):
        value = nested.get(field_name)
        if value not in (None, ""):
            return value

    return getattr(finding, field_name, default)



def generate_dashboard_data(job_id):
    """
    Retrieve an inspection job and prepare dashboard data.
    """

    job = db.session.get(AnalysisJob, job_id)

    if job is None:
        return None

    findings = (
        InspectionFinding.query
        .filter_by(job_id=job_id)
        .order_by(InspectionFinding.id.asc())
        .all()
    )

    # Hide findings that are not intended for report display.
    findings = [
        finding
        for finding in findings
        if is_visible_finding(finding)
    ]

    # Deduplicate findings to protect against old duplicate rows.
    findings = deduplicate_findings(findings)

    severity_count = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    security_findings = []
    quality_findings = []

    total_penalty = 0

    for finding in findings:

        severity = (finding.severity or "Unknown").strip().lower()

        # Count recognized severity levels.
        if severity in SEVERITY_PENALTIES:
            display_severity = severity.capitalize()
            severity_count[display_severity] += 1
            total_penalty += SEVERITY_PENALTIES[severity]

        # Attach remediation details from the remediation_results table.
        remediation = getattr(finding, "remediation", None)

        finding.root_cause = (
            getattr(remediation, "root_cause", None)
            if remediation is not None
            else None
        )
        finding.vulnerability_description = (
            getattr(remediation, "vulnerability_description", None)
            if remediation is not None
            else finding.description
        )
        finding.recommended_solution = (
            getattr(remediation, "recommended_solution", None)
            if remediation is not None
            else finding.recommendation
        )
        finding.corrected_code = (
            get_remediation_value(finding, "corrected_code")
            or get_remediation_value(finding, "recommended_code")
        )
        finding.recommended_code = finding.corrected_code

        finding.explanation = (
            getattr(remediation, "correction_explanation", None)
            if remediation is not None
            else None
        )
        finding.correction_explanation = finding.explanation

        best_practices = (
            getattr(remediation, "best_practices", None)
            if remediation is not None
            else None
        )
        if isinstance(best_practices, str):
            try:
                best_practices = json.loads(best_practices)
            except json.JSONDecodeError:
                best_practices = [best_practices]
        finding.best_practices = (
            best_practices
            if isinstance(best_practices, list)
            else ([] if best_practices is None else [str(best_practices)])
        )

        finding.remediation_owasp_reference = (
            getattr(remediation, "owasp_reference", None)
            if remediation is not None
            else finding.owasp_category
        )

        if finding.recommended_solution:
            finding.recommendation = finding.recommended_solution

        if finding.remediation_owasp_reference:
            finding.owasp_category = finding.remediation_owasp_reference

        # Classify and group the finding.
        finding.category = get_finding_category(finding)

        if finding.category == "Security":
            security_findings.append(finding)
        else:
            quality_findings.append(finding)

    health_score = max(0, 100 - total_penalty)

    total_findings = len(findings)

    # Parse PR summary if it was saved as JSON text.
    pr_summary = job.pr_summary or {}
    if isinstance(pr_summary, str):
        try:
            pr_summary = json.loads(pr_summary)
        except (json.JSONDecodeError, TypeError):
            pr_summary = {}

    # Fallback if no PR summary has been saved yet.
    if not pr_summary:
        if severity_count["Critical"] > 0 or severity_count["High"] > 0:
            review_status = "Changes requested"
        elif total_findings > 0:
            review_status = "Review recommended"
        else:
            review_status = "No findings detected"

        prioritized_findings = sorted(
            findings,
            key=lambda item: (
                SEVERITY_PENALTIES.get(
                    (item.severity or "").lower(), 0
                ) * -1
            )
        )

        pr_summary = {
            "review_status": review_status,
            "executive_overview": (
                f"The inspection detected {total_findings} findings. "
                "Resolve critical and high-severity issues before merging."
                if total_findings
                else "No findings were returned by the inspection."
            ),
            "prioritized_fix_list": [
                {
                    "severity": item.severity,
                    "issue_type": item.issue_type,
                    "file_name": item.file_name,
                    "line_number": item.line_number,
                    "recommendation": item.recommendation
                }
                for item in prioritized_findings
            ],
            "merge_recommendation": (
                "Critical issues require immediate attention."
                if severity_count["Critical"] > 0
                else (
                    "Resolve high-severity issues before merging."
                    if severity_count["High"] > 0
                    else "Review the findings before merging."
                    if total_findings > 0
                    else "No findings detected."
                )
            )
        }

    return {
        "job_id": job.id,
        "file_name": job.file_name,
        "language": job.language,
        "analysis_timestamp": job.analysis_timestamp,
        "status": job.status,

        "code_health_score": health_score,
        "total_findings": total_findings,

        "security_count": len(security_findings),
        "quality_count": len(quality_findings),

        "severity_count": severity_count,

        "security_findings": security_findings,
        "quality_findings": quality_findings,
        "findings": findings,

        "pr_summary": pr_summary
    }

import os
import logging
import time

from dotenv import load_dotenv
from google import genai

load_dotenv()

logger = logging.getLogger(__name__)


class PRSummaryAgent:

    def __init__(self):
        api_key = (
            os.getenv("GEMINI_API_KEY")
            or os.getenv("gemini_api_key")
        )

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        self.client = None

        if api_key:
            self.client = genai.Client(api_key=api_key)

    @staticmethod
    def get_value(finding, field, default=None):
        """
        Read a field from either a dictionary
        or an SQLAlchemy model object.
        """
        if isinstance(finding, dict):
            return finding.get(field, default)

        return getattr(finding, field, default)

    def calculate_severity_count(self, findings):
        severity_count = {
            "Critical": 0,
            "High": 0,
            "Medium": 0,
            "Low": 0
        }

        for finding in findings:
            severity = self.get_value(
                finding, "severity", "Low"
            )

            severity = str(severity or "Low").strip().capitalize()

            if severity in severity_count:
                severity_count[severity] += 1

        return severity_count

    def calculate_health_score(self, severity_count):
        """
        Deterministic project scoring formula.

        Critical = 15 points deducted
        High     = 10 points deducted
        Medium   = 5 points deducted
        Low      = 2 points deducted

        Minimum score is 0.
        """
        deductions = (
            severity_count["Critical"] * 15
            + severity_count["High"] * 10
            + severity_count["Medium"] * 5
            + severity_count["Low"] * 2
        )

        return max(0, 100 - deductions)

    def get_prioritized_findings(self, findings):
        severity_order = {
            "Critical": 1,
            "High": 2,
            "Medium": 3,
            "Low": 4
        }

        prioritized = []

        for finding in findings:
            issue_type = (
                self.get_value(finding, "issue_type")
                or self.get_value(finding, "issue")
                or "Unknown Issue"
            )

            severity = str(
                self.get_value(finding, "severity", "Low")
                or "Low"
            ).strip().capitalize()

            file_name = self.get_value(
                finding, "file_name", ""
            )

            line_number = self.get_value(
                finding, "line_number"
            )

            remediation = (
                self.get_value(finding, "recommended_solution")
                or self.get_value(finding, "recommendation")
                or ""
            )

            prioritized.append({
                "severity": severity,
                "issue_type": str(issue_type),
                "file_name": file_name,
                "line_number": line_number,
                "recommendation": remediation,
                "corrected_code": self.get_value(
                    finding,
                    "corrected_code",
                    ""
                ),
                "best_practices": self.get_value(
                    finding,
                    "best_practices",
                    []
                ),
                "remediation_status": self.get_value(
                    finding,
                    "remediation_status",
                    "unknown"
                )
            })

        prioritized.sort(
            key=lambda item: severity_order.get(
                item["severity"], 5
            )
        )

        return prioritized

    def generate_executive_overview(
        self,
        findings,
        severity_count,
        health_score
    ):
        if not findings:
            return (
                "No findings were detected during the inspection. "
                "Review the analysis coverage before approving the code."
            )

        if not self.client:
            return (
                "The submitted code has inspection findings that "
                "should be reviewed before merging. Address critical "
                "and high-severity issues first, then resolve the "
                "remaining code quality concerns."
            )

        findings_text = []

        for finding in findings:
            findings_text.append({
                "issue_type": (
                    self.get_value(finding, "issue_type")
                    or self.get_value(finding, "issue")
                    or "Unknown Issue"
                ),
                "severity": self.get_value(
                    finding, "severity", "Unknown"
                ),
                "description": self.get_value(
                    finding, "description", ""
                ),
                "recommendation": (
                    self.get_value(finding, "recommendation", "")
                    or self.get_value(
                        finding, "recommended_solution", ""
                    )
                ),
                "corrected_code": self.get_value(
                    finding, "corrected_code", ""
                )
            })

        prompt = f"""
You are a senior software engineer reviewing a pull request.

Analyze the following code inspection findings.

Severity counts calculated by the application:
{severity_count}

Code health score calculated by the application:
{health_score}/100

Inspection findings:
{findings_text}

Write a professional pull-request review containing:

1. A concise executive overview.
2. The main security and code quality concerns.
3. Recommended actions before merging.
4. A short concluding review recommendation.

Rules:
- Use only the supplied findings.
- Do not invent vulnerabilities or statistics.
- Do not recalculate severity counts or health score.
- Prioritize critical and high-severity issues.
- Mention remediation progress only when corrected code is supplied.
- Keep the response professional and concise.
"""

        try:
            last_error = None
            for attempt in range(3):
                try:
                    response = self.client.models.generate_content(
                        model=self.model,
                        contents=prompt
                    )
                    return (
                        response.text.strip()
                        if response.text
                        else "Executive overview could not be generated."
                    )
                except Exception as error:
                    last_error = error
                    error_text = str(error).lower()
                    if "503" not in error_text and "unavailable" not in error_text:
                        break
                    if attempt < 2:
                        time.sleep(2 ** attempt)

            logger.exception(
                "Gemini failed to generate PR executive overview: %s",
                last_error
            )

            return (
                "The submitted code contains inspection findings. "
                "Review the prioritized findings and resolve critical "
                "and high-severity issues before merging."
            )

        except Exception:
            logger.exception(
                "Gemini failed to generate PR executive overview."
            )

            return (
                "The submitted code contains inspection findings. "
                "Review the prioritized findings and resolve critical "
                "and high-severity issues before merging."
            )

    def generate_summary(self, findings):
        findings = list(findings or [])

        severity_count = self.calculate_severity_count(findings)

        health_score = self.calculate_health_score(
            severity_count
        )

        prioritized_findings = self.get_prioritized_findings(
            findings
        )

        total_findings = len(findings)

        critical_count = severity_count["Critical"]
        high_count = severity_count["High"]
        medium_low_count = (
            severity_count["Medium"] + severity_count["Low"]
        )

        if critical_count > 0 or high_count > 0:
            review_status = "Changes requested"
        elif total_findings > 0:
            review_status = "Review recommended"
        else:
            review_status = "No findings detected"

        executive_overview = self.generate_executive_overview(
            findings,
            severity_count,
            health_score
        )

        return {
            "status": "success",
            "review_status": review_status,
            "code_health_score": health_score,
            "total_findings": total_findings,
            "critical_issues": critical_count,
            "high_severity": high_count,
            "medium_low": medium_low_count,
            "severity_count": severity_count,
            "executive_overview": executive_overview,
            "prioritized_fix_list": prioritized_findings,
            "merge_recommendation": (
                "Critical issues require immediate attention."
                if critical_count > 0
                else (
                    "Resolve high-severity issues before merging."
                    if high_count > 0
                    else "Review the findings before merging."
                    if total_findings > 0
                    else "No findings were returned by the inspection."
                )
            )
        }

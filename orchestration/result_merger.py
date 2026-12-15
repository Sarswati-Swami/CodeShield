def merge_findings(quality, security):

    findings = []

    findings.extend(quality or [])
    findings.extend(security or [])

    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3
    }

    return sorted(
        findings,
        key=lambda item: severity_order.get(
            str(item.get("severity", "")).lower(),
            4
        )
    )


def generate_severity_summary(findings):

    summary = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }

    for finding in findings:

        severity = str(
            finding.get("severity", "")
        ).lower()

        if severity in summary:
            summary[severity] += 1

    return summary


def get_finding_value(finding, *names, default=""):
    for name in names:
        if isinstance(finding, dict):
            value = finding.get(name)
        else:
            value = getattr(finding, name, None)

        if value not in (None, ""):
            return value

    return default


def deduplicate_findings(findings):
    """Remove duplicate reports while retaining distinct occurrences."""

    unique_findings = []
    seen = set()

    for finding in findings or []:
        issue_type = str(get_finding_value(
            finding,
            "issue_type", "issue", "vulnerability", "type", "cwe"
        )).strip().lower()

        issue_type = " ".join(issue_type.split())

        if not issue_type:
            issue_type = str(get_finding_value(
                finding,
                "description", "message", "vulnerability_description",
                default="unknown issue"
            )).strip().lower()
            issue_type = " ".join(issue_type.split())[:180]

        file_name = str(get_finding_value(
            finding, "file_name", "filename", "file", "path"
        )).strip().replace("\\", "/").lower()
        line_number = get_finding_value(
            finding, "line_number", "line", default=None
        )

        if line_number not in (None, ""):
            location = (file_name, str(line_number).strip())
        else:
            description = str(get_finding_value(
                finding, "description", "message", "issue_text",
                default=""
            )).strip().lower()
            location = (file_name, "", " ".join(description.split()))

        fingerprint = (issue_type, *location)

        if issue_type and fingerprint not in seen:
            seen.add(fingerprint)
            unique_findings.append(finding)

    return unique_findings


def is_visible_finding(finding):
    """Return True for findings that should be shown in reports."""

    issue_type = str(get_finding_value(
        finding,
        "issue_type", "issue", "type", "vulnerability", "message",
        default=""
    )).strip().lower()

    issue_type = " ".join(issue_type.split())

    remediation = getattr(finding, "remediation", None)
    remediation_status = str(
        getattr(remediation, "status", "")
        or ""
    ).strip().lower()

    error_markers = (
        issue_type in {
            "error",
            "unknown issue",
            "unknown finding",
            "analysis error",
            "inspection error",
            "code analysis error",
            "security analysis error"
        }
        or issue_type.startswith("error:")
        or issue_type.startswith("error -")
    )

    # Remediation failure is not an inspection finding. Keep the original
    # finding visible and show the remediation status separately.

    if error_markers:
        return False

    if "cyclomatic complexity" in issue_type:
        return False

    return True

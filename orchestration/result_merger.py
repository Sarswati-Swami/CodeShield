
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

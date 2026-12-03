def generate_unified_report(result):
    findings = result.get("findings", [])

    quality_findings = [
        f for f in findings
        if f.get("agent") == "Code Analysis Agent"
    ]

    security_findings = [
        f for f in findings
        if f.get("agent") == "Security Analysis Agent"
    ]

    severity_summary = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for finding in findings:
        severity = finding.get("severity", "Low")
        if severity in severity_summary:
            severity_summary[severity] += 1

    return {
        "total_issues": len(findings),
        "code_quality_issues": len(quality_findings),
        "security_vulnerabilities": len(security_findings),
        "severity_summary": severity_summary,
        "findings": findings
    }
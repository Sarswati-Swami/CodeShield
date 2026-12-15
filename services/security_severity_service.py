SEVERITY_SCORES = {
    "Critical": 95,
    "High": 80,
    "Medium": 55,
    "Low": 25
}

def normalize_scanner_severity(finding):

    tool = finding.get("tool", "")
    rule_id = str(finding.get("rule_id", "")).upper()
    vulnerability = str(
        finding.get("vulnerability", "")
    ).upper()
    message = str(finding.get("message", "")).upper()

    sql_injection = (
        rule_id == "B608"
        or "SQL_INJECTION" in rule_id
        or "SQL INJECTION" in rule_id
        or "CWE-89" in str(finding.get("cwe", "")).upper()
        or "SQL INJECTION" in vulnerability
        or "SQL INJECTION" in message
    )

    if sql_injection:
        return "Critical"

    # Bandit severity
    if tool == "Bandit":

        severity = finding.get("severity", "").upper()

        mapping = {
            "LOW": "Low",
            "MEDIUM": "Medium",
            "HIGH": "High"
        }

        return mapping.get(severity, "Unclassified")

    # SpotBugs priority
    if "SpotBugs" in tool:

        priority = str(finding.get("priority", ""))

        mapping = {
            "1": "High",
            "2": "Medium",
            "3": "Low"
        }

        return mapping.get(priority, "Unclassified")

    # PMD priority
    if tool == "PMD":

        priority = str(finding.get("priority", ""))

        mapping = {
            "1": "High",
            "2": "High",
            "3": "Medium",
            "4": "Low",
            "5": "Low"
        }

        return mapping.get(priority, "Unclassified")

    return "Unclassified"

def normalize_confidence(finding):

    confidence = finding.get("confidence")

    if not confidence:
        return "Not Available"

    confidence = str(confidence).upper()

    mapping = {
        "HIGH": "High",
        "MEDIUM": "Medium",
        "LOW": "Low"
    }

    return mapping.get(confidence, "Not Available")

def classify_security_finding(finding):

    severity = normalize_scanner_severity(finding)

    confidence = normalize_confidence(finding)

    score = SEVERITY_SCORES.get(severity)

    return {
        **finding,

        "scanner_severity": finding.get(
            "severity",
            finding.get("priority")
        ),

        "severity": severity,

        "confidence": confidence,

        "severity_score": score
    }


def classify_all_security_findings(findings):

    classified_findings = []

    for finding in findings:

        classified = classify_security_finding(finding)

        classified_findings.append(classified)

    return classified_findings

def calculate_security_score(findings):

    if not findings:
        return 100

    penalties = {
        "Critical": 30,
        "High": 20,
        "Medium": 10,
        "Low": 3
    }

    total_penalty = sum(
        penalties.get(finding.get("severity"), 0)
        for finding in findings
    )

    return max(0, 100 - total_penalty)

def generate_severity_summary(findings):

    summary = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Unclassified": 0
    }

    for finding in findings:

        severity = finding.get(
            "severity",
            "Unclassified"
        )

        if severity not in summary:
            severity = "Unclassified"

        summary[severity] += 1

    return summary

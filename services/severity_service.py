SEVERITY_THRESHOLDS = {
    "complexity": {
        "critical": 30,
        "high": 20,
        "medium": 11,
        "low": 1
    },

    "maintainability_index": {
        "critical": 10,
        "high": 20,
        "medium": 40
    },

    "long_method": {
        "medium": 50,
        "high": 100
    }
}
def calculate_severity(complexity):

    if complexity >= 30:
        return "Critical"

    elif complexity >= 20:
        return "High"

    elif complexity >= 11:
        return "Medium"

    else:
        return "Low"
def calculate_maintainability_severity(index):

    if index < 10:
        return "Critical"

    elif index < 20:
        return "High"

    elif index < 40:
        return "Medium"

    else:
        return "Low"

def classify_issue(issue):

    tool = issue.get("tool", "").lower()

    rule = str(issue.get("type", "")).lower()

    message = str(issue.get("message", "")).lower()

    text = rule + " " + message

    # Critical issues
    if any(word in text for word in [
        "architectural",
        "extremely complex",
        "severe maintainability"
    ]):
        return "Critical"

    # High issues
    if any(word in text for word in [
        "cyclomatic complexity",
        "too many branches",
        "too many nested blocks",
        "too many statements"
    ]):
        return "High"

    # Medium issues
    if any(word in text for word in [
        "duplicate",
        "long method",
        "method length",
        "too many lines"
    ]):
        return "Medium"

    # Low issues
    if tool == "checkstyle":
        return "Low"

    if any(word in text for word in [
        "naming",
        "unused variable",
        "unused import",
        "missing docstring",
        "formatting",
        "indentation"
    ]):
        return "Low"

    # Preserve a known severity if no rule matches
    existing = issue.get("severity", "Low")

    if existing in ["Critical", "High", "Medium", "Low"]:
        return existing

    return "Low"

SEVERITY_SCORES = {
    "Critical": 95,
    "High": 80,
    "Medium": 55,
    "Low": 25
}


def get_severity_score(severity):
    severity_scores = {
            "Critical": 10,
            "High": 8,
            "Medium": 5,
            "Low": 2,
            "Info": 1
    }

    return severity_scores.get(severity, 0)



def score_finding(issue):

    severity = classify_issue(issue)

    score = get_severity_score(severity)

    return {
        **issue,
        "severity": severity,
        "severity_score": score
    }


def calculate_overall_score(findings):

    if not findings:
        return 100

    penalties = {
        "Critical": 25,
        "High": 15,
        "Medium": 7,
        "Low": 2
    }

    total_penalty = sum(
        penalties.get(item["severity"], 0)
        for item in findings
    )

    return max(0, 100 - total_penalty)
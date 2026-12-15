from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from orchestration.result_merger import deduplicate_findings


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = PROJECT_ROOT / "templates"


def test_dashboard_displays_unique_findings_without_changing_card_structure():
    environment = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html"]),
    )

    def fake_url_for(endpoint, **values):
        if endpoint == "findings_page":
            return f"/findings/{values['job_id']}"
        if endpoint == "static":
            return f"/static/{values['filename']}"
        return "/chat"

    environment.globals["url_for"] = fake_url_for
    template = environment.get_template("dashboard.html")
    data = {
        "job_id": 17,
        "status": "completed",
        "language": "Python",
        "code_health_score": 80,
        "total_findings": 0,
        "security_count": 0,
        "quality_count": 0,
        "severity_count": {"Critical": 1, "High": 1, "Medium": 0, "Low": 0},
        "pr_summary": {
            "review_status": "Changes requested",
            "executive_overview": "Resolve critical SQL injection issues.",
            "merge_recommendation": "Do not merge until the critical issue is fixed.",
            "prioritized_fix_list": [
                {
                    "severity": "Critical",
                    "issue_type": "SQL Injection",
                    "file_name": "src/first.py",
                    "line_number": 12,
                    "recommendation": "Use parameterized queries.",
                }
            ],
        },
        "findings": deduplicate_findings([
            {
                "issue_type": "SQL Injection",
                "severity": "Critical",
                "agent_name": "Security Analysis Agent",
                "file_name": "src/first.py",
                "line_number": 12,
                "description": "Unsafe query construction.",
                "root_cause": "Input was concatenated into SQL.",
                "recommendation": "Use parameterized queries.",
                "corrected_code": "cursor.execute(sql, (value,))",
                "explanation": "Parameters keep data separate from SQL.",
                "best_practices": [],
                "owasp_category": "A03:2021",
                "remediation": {"status": "success"},
            },
            {
                "issue_type": "SQL Injection",
                "severity": "Critical",
                "agent_name": "Security Analysis Agent",
                "file_name": "src/first.py",
                "line_number": 12,
                "description": "Duplicate report from another scanner.",
                "recommendation": "Use parameterized queries.",
                "corrected_code": "cursor.execute(sql, (value,))",
            },
            {
                "issue_type": "SQL Injection",
                "severity": "High",
                "agent_name": "Security Analysis Agent",
                "file_name": "src/second.py",
                "line_number": 28,
                "description": "Another unsafe query.",
                "recommendation": "Use parameterized queries.",
                "corrected_code": "cursor.execute(sql, (name,))",
                "best_practices": [],
                "owasp_category": "A03:2021",
            },
        ]),
    }
    data["total_findings"] = len(data["findings"])
    data["security_count"] = len(data["findings"])

    rendered = template.render(data=data)

    assert data["total_findings"] == 2
    assert rendered.count('class="finding-card"') == 2
    assert rendered.count("<h3>SQL Injection</h3>") == 2
    assert "Unsafe query construction." in rendered
    assert "Another unsafe query." in rendered
    assert "Duplicate report from another scanner." not in rendered
    assert "Detected by Security Analysis Agent" not in rendered
    assert "PR REVIEW RESULT" in rendered
    assert "Changes requested" in rendered
    assert "Resolve critical SQL injection issues." in rendered
    assert "80/100" in rendered
    assert "Total Unique Findings" in rendered
    assert "Do not merge until the critical issue is fixed." in rendered
    assert "Prioritized Fixes" in rendered
    assert "src/first.py:12" in rendered

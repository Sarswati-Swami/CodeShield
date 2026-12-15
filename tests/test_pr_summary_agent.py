from agents.pr_summary_agent import PRSummaryAgent


def test_pr_summary_agent():
    agent = PRSummaryAgent()
    agent.client = None

    findings = [
        {
            "issue_type": "SQL Injection",
            "severity": "Critical",
            "description": "Unsafe SQL query construction."
        },
        {
            "issue_type": "Hardcoded Password",
            "severity": "Critical",
            "description": "Password stored directly in source code."
        },
        {
            "issue_type": "Weak Cryptographic Practice",
            "severity": "High"
        },
        {
            "issue_type": "Code Duplication",
            "severity": "Medium"
        }
    ]

    summary = agent.generate_summary(findings)

    assert summary["status"] == "success"
    assert summary["total_findings"] == 4
    assert summary["critical_issues"] == 2
    assert summary["high_severity"] == 1
    assert summary["medium_low"] == 1

    print(summary)


if __name__ == "__main__":
    test_pr_summary_agent()
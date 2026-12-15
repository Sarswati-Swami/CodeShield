from orchestration.result_merger import deduplicate_findings


def test_deduplicate_findings_keeps_same_issue_at_distinct_locations():
    findings = [
        {
            "issue_type": "SQL Injection",
            "file_name": "src/first.py",
            "line_number": 12,
            "description": "Unsafe query.",
        },
        {
            "issue_type": "SQL Injection",
            "file_name": "src/first.py",
            "line_number": 12,
            "description": "Same finding reported by another scanner.",
        },
        {
            "issue_type": "SQL Injection",
            "file_name": "src/first.py",
            "line_number": 28,
            "description": "Another unsafe query.",
        },
        {
            "issue_type": "SQL Injection",
            "file_name": "src/second.py",
            "line_number": 12,
            "description": "Unsafe query in another file.",
        },
    ]

    unique = deduplicate_findings(findings)

    assert len(unique) == 3
    assert [(item["file_name"], item["line_number"]) for item in unique] == [
        ("src/first.py", 12),
        ("src/first.py", 28),
        ("src/second.py", 12),
    ]

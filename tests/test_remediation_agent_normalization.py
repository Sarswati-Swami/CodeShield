import json
from types import SimpleNamespace

from agents.remediation_agent import RemediationAgent


class FakeModels:
    def __init__(self, payload=None):
        self.request = None
        self.payload = payload or {
            "finding_name": "SQL Injection",
            "vulnerability_description": "Unsafe SQL query construction.",
            "root_cause": "Input is concatenated into a query.",
            "recommended_solution": "Use parameterized queries.",
            "corrected_code": "cursor.execute(sql, (username,))",
            "correction_explanation": "Parameters keep data separate from SQL.",
            "best_practices": ["Use parameterized queries."],
            "owasp_reference": "Not specified.",
        }

    def generate_content(self, **kwargs):
        self.request = kwargs
        return SimpleNamespace(text=json.dumps(self.payload))


def test_remediation_accepts_scanner_message_and_type_aliases():
    agent = RemediationAgent()
    models = FakeModels()
    agent.client = SimpleNamespace(models=models)

    result = agent.generate_remediation({
        "type": "SQL Injection",
        "message": "User input is concatenated into a SQL query.",
        "line": 12,
        "file": "app.py",
        "tool": "Bandit",
    })

    assert result["status"] == "success"
    assert result["corrected_code"] == "cursor.execute(sql, (username,))"
    assert "User input is concatenated" in models.request["contents"]
    assert "SQL Injection" in models.request["contents"]


def test_remediation_skips_finding_without_description_or_name():
    agent = RemediationAgent()
    models = FakeModels()
    agent.client = SimpleNamespace(models=models)

    result = agent.generate_remediation({"severity": "High"})

    assert result["status"] == "error"
    assert "missing a description and issue name" in result["message"]
    assert models.request is None


def test_remediation_rejects_response_without_corrected_code():
    agent = RemediationAgent()
    models = FakeModels({"finding_name": "SQL Injection"})
    agent.client = SimpleNamespace(models=models)

    result = agent.generate_remediation({
        "type": "SQL Injection",
        "message": "Unsafe SQL query construction.",
    })

    assert result["status"] == "error"
    assert models.request is not None


class FailingModels:
    def __init__(self, error):
        self.error = error
        self.models = []

    def generate_content(self, **kwargs):
        self.models.append(kwargs["model"])
        raise RuntimeError(self.error)


def test_remediation_reports_sanitized_underlying_gemini_error(monkeypatch):
    monkeypatch.setattr("agents.remediation_agent.time.sleep", lambda _: None)
    agent = RemediationAgent()
    agent.api_key = "test-secret-key"
    models = FailingModels("503 UNAVAILABLE; key=test-secret-key")
    agent.client = SimpleNamespace(models=models)

    result = agent.generate_remediation({
        "type": "SQL Injection",
        "message": "Unsafe SQL query construction.",
    })

    assert result["status"] == "error"
    assert "503 UNAVAILABLE" in result["message"]
    assert "test-secret-key" not in result["message"]
    assert "[REDACTED]" in result["message"]
    assert len(models.models) == 9


def test_remediation_stops_fallback_after_quota_exhaustion():
    agent = RemediationAgent()
    models = FailingModels("429 RESOURCE_EXHAUSTED daily quota exceeded")
    agent.client = SimpleNamespace(models=models)

    result = agent.generate_remediation({
        "type": "SQL Injection",
        "message": "Unsafe SQL query construction.",
    })

    assert result["status"] == "error"
    assert "429 RESOURCE_EXHAUSTED" in result["message"]
    assert len(models.models) == 1


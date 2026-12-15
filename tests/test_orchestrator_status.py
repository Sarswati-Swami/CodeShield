import pytest

from orchestration.orchestrator import determine_inspection_status


@pytest.mark.parametrize(
    ("code_status", "security_status", "expected"),
    [
        ("completed", "success", "success"),
        ("completed", "error", "partial"),
        ("partial", "success", "partial"),
        ("error", "error", "error"),
        ("unknown", "error", "error"),
    ],
)
def test_determine_inspection_status(code_status, security_status, expected):
    result = determine_inspection_status(
        {"status": code_status},
        {"status": security_status},
    )

    assert result == expected


from config.owasp_mapping import (
    OWASP_RULE_MAPPING,
    OWASP_CATEGORIES
)


def map_finding_to_owasp(finding):

    tool = finding.get("tool", "")
    rule_id = finding.get("rule_id", "")

    # Find the scanner's rule mapping
    tool_mapping = OWASP_RULE_MAPPING.get(tool, {})

    mapping = tool_mapping.get(rule_id)

    # No verified mapping available
    if not mapping or not mapping.get("owasp"):

        return {
            **finding,
            "cwe": (
                mapping.get("cwe")
                if mapping else finding.get("cwe")
            ),
            "owasp_category": "Unmapped",
            "owasp_category_name": "No verified OWASP mapping",
            "mapping_status": "unmapped",
            "mapping_reason": (
                mapping.get("reason")
                if mapping else
                "No matching rule in OWASP mapping configuration"
            )
        }

    category_id = mapping["owasp"]

    return {
        **finding,

        "cwe": mapping.get("cwe"),

        "owasp_category": category_id,

        "owasp_category_name": OWASP_CATEGORIES.get(
            category_id,
            "Unknown OWASP Category"
        ),

        "mapping_status": "mapped",

        "mapping_reason": mapping.get("reason")
    }


def map_all_findings(findings):

    mapped_findings = []

    for finding in findings:

        mapped = map_finding_to_owasp(finding)

        mapped_findings.append(mapped)

    return mapped_findings

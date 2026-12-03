
# OWASP Top 10:2025 category definitions

OWASP_CATEGORIES = {
    "A01:2025": "Broken Access Control",
    "A02:2025": "Security Misconfiguration",
    "A03:2025": "Software Supply Chain Failures",
    "A04:2025": "Cryptographic Failures",
    "A05:2025": "Injection",
    "A06:2025": "Insecure Design",
    "A07:2025": "Authentication Failures",
    "A08:2025": "Software or Data Integrity Failures",
    "A09:2025": "Security Logging and Alerting Failures",
    "A10:2025": "Mishandling of Exceptional Conditions"
}


# Exact scanner rule ID -> OWASP mapping
# These are initial mappings and must be verified
# against the actual rule and vulnerability evidence.

OWASP_RULE_MAPPING = {

    "Bandit": {

        # Possible SQL injection
        "B608": {
            "cwe": "CWE-89",
            "owasp": "A05:2025",
            "reason": "Potential SQL injection pattern"
        },

        # Hardcoded password
        "B105": {
            "cwe": "CWE-259",
            "owasp": "A07:2025",
            "reason": "Potential hardcoded password"
        },

        # Weak cryptographic algorithm
        "B324": {
            "cwe": "CWE-327",
            "owasp": "A04:2025",
            "reason": "Use of potentially weak cryptography"
        },

        # Potentially unsafe shell execution
        "B602": {
            "cwe": None,
            "owasp": None,
            "reason": "Requires evidence of untrusted input reaching a shell"
        },

        # Insecure temporary file usage
        "B108": {
            "cwe": None,
            "owasp": None,
            "reason": "Requires contextual review"
        }
    },

    "PMD": {

        "HardCodedCryptoKey": {
            "cwe": "CWE-321",
            "owasp": "A04:2025",
            "reason": "Hardcoded cryptographic key"
        },

        "InsecureCryptoIv": {
            "cwe": "CWE-329",
            "owasp": "A04:2025",
            "reason": "Potentially insecure initialization vector"
        }
    },

    "SpotBugs + FindSecBugs": {

        # Illustrative rule IDs; verify the IDs
        # emitted by your installed FindSecBugs version.

        "SQL_INJECTION_JDBC": {
            "cwe": "CWE-89",
            "owasp": "A05:2025",
            "reason": "SQL injection in JDBC usage"
        },

        "COMMAND_INJECTION": {
            "cwe": "CWE-78",
            "owasp": "A05:2025",
            "reason": "Potential OS command injection"
        },

        "WEAK_MESSAGE_DIGEST_MD5": {
            "cwe": "CWE-327",
            "owasp": "A04:2025",
            "reason": "Use of weak cryptographic digest"
        }
    }
}

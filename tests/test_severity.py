from services.severity_service import (
    calculate_severity,
    calculate_maintainability_severity,
    score_finding,
    calculate_overall_score
)


# Test complexity
print("Complexity Tests")

for value in [5, 12, 22, 35]:
    print(value, calculate_severity(value))


# Test maintainability
print("\nMaintainability Tests")

for value in [5, 15, 30, 75]:
    print(value, calculate_maintainability_severity(value))


# Test issue classification
print("\nIssue Classification")

issues = [
    {
        "tool": "PMD",
        "type": "DuplicateCode",
        "message": "Duplicate code detected"
    },
    {
        "tool": "Checkstyle",
        "type": "NamingConvention",
        "message": "Invalid variable naming"
    }
]

results = [score_finding(x) for x in issues]

for result in results:
    print(result)

print(
    "\nOverall Score:",
    calculate_overall_score(results)
)
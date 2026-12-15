import fitz


PAGE_WIDTH = 595
PAGE_HEIGHT = 842
MARGIN = 42


def _safe(value, default="Not available"):
    if value is None:
        return default
    value = str(value).strip()
    return value if value else default


def _new_page(doc):
    page = doc.new_page(width=PAGE_WIDTH, height=PAGE_HEIGHT)
    return page, MARGIN


def generate_pdf_report(data, chat_messages=None):
    doc = fitz.open()
    page, y = _new_page(doc)

    def line(text, size=10, bold=False, color=(25, 35, 55), gap=5):
        nonlocal y, page
        page_height = PAGE_HEIGHT - MARGIN
        fontname = "helv" if not bold else "hebo"
        max_width = PAGE_WIDTH - (2 * MARGIN)
        words = str(text).replace("\r", "").split()
        lines = []
        current = ""
        for word in words:
            candidate = word if not current else current + " " + word
            if fitz.get_text_length(candidate, fontname=fontname, fontsize=size) <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        if not lines:
            lines = [""]

        for wrapped in lines:
            if y + size + 8 > page_height:
                page, y = _new_page(doc)
            page.insert_text((MARGIN, y), wrapped, fontsize=size, fontname=fontname,
                             color=tuple(component / 255 for component in color))
            y += size + gap
        y += 2

    def heading(text):
        line(text, size=15, bold=True, color=(8, 121, 151), gap=8)

    heading("CodeShield Inspection Report")
    line("File: " + _safe(data.get("file_name")), 11)
    line("Language: " + _safe(data.get("language")), 10)
    line("Status: " + _safe(data.get("status")), 10)
    line("Analysis Time: " + _safe(data.get("analysis_timestamp")), 10)
    line("")

    heading("Executive Summary")
    line("Code Health Score: " + str(data.get("code_health_score", 0)) + "/100", 11, bold=True)
    line("Total Findings: " + str(data.get("total_findings", 0)), 10)
    line("Security Findings: " + str(data.get("security_count", 0)), 10)
    line("Quality Findings: " + str(data.get("quality_count", 0)), 10)

    severity_count = data.get("severity_count", {})
    line("Severity: " + ", ".join(
        str(level) + "=" + str(severity_count.get(level, 0))
        for level in ("Critical", "High", "Medium", "Low")
    ), 10)

    pr_summary = data.get("pr_summary", {}) or {}
    heading("PR Summary")
    line("Review Status: " + _safe(pr_summary.get("review_status")), 11, bold=True)
    line(pr_summary.get("executive_overview"), 10)
    line("Merge Recommendation: " + _safe(pr_summary.get("merge_recommendation")), 10)

    prioritized = pr_summary.get("prioritized_fix_list", []) or []
    if prioritized:
        line("Prioritized Fixes:", 11, bold=True)
        for index, fix in enumerate(prioritized, 1):
            location = fix.get("file_name") or "Unknown file"
            if fix.get("line_number"):
                location += ":" + str(fix.get("line_number"))
            line(str(index) + ". [" + _safe(fix.get("severity"), "Unspecified") + "] " +
                 _safe(fix.get("issue_type"), "Finding") + " - " + location, 10)
            recommendation = fix.get("recommendation") or fix.get("recommended_solution")
            if recommendation:
                line(recommendation, 9, color=(75, 85, 105))

    heading("All Finding Details")
    findings = data.get("findings", []) or []
    if not findings:
        line("No findings available.", 10)

    for index, finding in enumerate(findings, 1):
        line(str(index) + ". " + _safe(finding.issue_type, "Finding"), 12, bold=True,
             color=(30, 40, 65))
        line("Severity: " + _safe(finding.severity, "Unspecified") +
             " | Category: " + _safe(finding.category, "Unspecified") +
             " | Agent: " + _safe(finding.agent_name, "Unknown"), 9)
        line("Location: " + _safe(finding.file_name, "Unknown file") +
             (":" + str(finding.line_number) if finding.line_number else ""), 9)
        line("Description: " + _safe(finding.description), 10)
        line("Root Cause: " + _safe(getattr(finding, "root_cause", None)), 10)
        line("OWASP: " + _safe(getattr(finding, "owasp_category", None)), 10)
        line("Recommended Fix: " + _safe(getattr(finding, "recommendation", None)), 10)

        corrected_code = getattr(finding, "corrected_code", None) or getattr(finding, "recommended_code", None)
        if corrected_code:
            line("Recommended Code:", 10, bold=True)
            line(str(corrected_code).replace("\t", "    "), 8, color=(55, 65, 85))

        explanation = getattr(finding, "explanation", None) or getattr(finding, "correction_explanation", None)
        if explanation:
            line("Explanation: " + str(explanation), 9)

        practices = getattr(finding, "best_practices", None)
        if practices:
            line("Best Practices:", 10, bold=True)
            for practice in practices:
                line("- " + str(practice), 9)

    heading("Code Assistant Conversation")
    if not chat_messages:
        line("No code assistant conversation was recorded.", 10)
    else:
        for message in chat_messages:
            role = "Question" if message.role == "question" else "Assistant Result"
            line(role + ": " + str(message.content), 10,
                 bold=(message.role == "question"), color=(30, 40, 65))

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


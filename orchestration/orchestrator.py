import json
import logging
import copy

from agents.code_analysis_agent import CodeAnalysisAgent
from agents.java_analysis_agent import JavaCodeAnalysisAgent
from agents.security_vulnerability_agent import SecurityAnalysisAgent
from agents.remediation_agent import RemediationAgent

from orchestration.rag_enricher import RAGEnricher

from orchestration.result_merger import (
    merge_findings,
    generate_severity_summary
)


logger = logging.getLogger(__name__)


def determine_inspection_status(code_result, security_result):
    """Combine analyzer statuses without hiding partial or total failures."""

    statuses = [
        str(result.get("status", "error")).lower()
        for result in (code_result, security_result)
    ]
    complete_statuses = {"success", "completed"}

    if all(status in complete_statuses for status in statuses):
        return "success"

    if any(
        status in complete_statuses or status == "partial"
        for status in statuses
    ):
        return "partial"

    return "error"


class InspectionOrchestrator:

    def __init__(self):

        self.code_agent = CodeAnalysisAgent()
        self.java_code_agent = JavaCodeAnalysisAgent()
        self.remediation_agent = RemediationAgent()
        self.rag_enricher = RAGEnricher()

    # -------------------------------------
    # RUN COMPLETE CODE INSPECTION
    # -------------------------------------

    def inspect(self, file_path, language):

        language = str(language).lower().strip()

        if language == "python":

            quality_agent = self.code_agent
            default_quality_agent_name = "Code Analysis Agent"

        elif language == "java":

            quality_agent = self.java_code_agent
            default_quality_agent_name = "Java Code Analysis Agent"

        else:

            return {
                "status": "error",
                "message": "Unsupported programming language.",
                "findings": [],
                "findings_with_remediation": [],
                "total_findings": 0,
                "severity_summary": generate_severity_summary([])
            }

        # ---------------------------------
        # READ SOURCE CODE
        # ---------------------------------

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as source_file:

                source_code = source_file.read()

        except Exception as error:

            logger.exception("Unable to read source file")

            return {
                "status": "error",
                "message": str(error),
                "findings": [],
                "findings_with_remediation": [],
                "total_findings": 0,
                "severity_summary": generate_severity_summary([])
            }

        # ---------------------------------
        # CODE QUALITY ANALYSIS
        # ---------------------------------

        try:

            code_result = quality_agent.analyze(file_path)

        except Exception as error:

            logger.exception("Code analysis failed")

            code_result = {
                "status": "error",
                "message": str(error),
                "issues": []
            }

        # ---------------------------------
        # SECURITY ANALYSIS
        # ---------------------------------

        try:

            security_result = SecurityAnalysisAgent(
                file_path,
                language
            )

        except Exception as error:

            logger.exception("Security analysis failed")

            security_result = {
                "status": "error",
                "message": str(error),
                "results": []
            }

        # ---------------------------------
        # COLLECT FINDINGS
        # ---------------------------------

        code_findings = code_result.get(
            "issues", []
        ) or []

        security_findings = security_result.get(
            "results", []
        ) or []

        for finding in code_findings:

            finding.setdefault(
                "agent",
                code_result.get(
                    "agent",
                    default_quality_agent_name
                )
            )

        for finding in security_findings:

            finding.setdefault(
                "agent",
                "Security Analysis Agent"
            )

        # ---------------------------------
        # MERGE FINDINGS
        # ---------------------------------

        merged_findings = merge_findings(
            code_findings,
            security_findings
        )

        # ---------------------------------
        # RAG ENRICHMENT
        # ---------------------------------

        try:

            rag_result = self.rag_enricher.enrich_findings(
                merged_findings,
                language
            )

            enriched_findings = rag_result.get(
                "findings",
                merged_findings
            )

            recommendations = rag_result.get(
                "recommendations",
                []
            )

        except Exception:

            logger.exception("RAG enrichment failed")

            enriched_findings = merged_findings
            recommendations = []

        # ---------------------------------
        # GENERATE RAG CONTEXT
        # ---------------------------------

        if isinstance(recommendations, str):

            rag_context = recommendations

        else:

            rag_context = json.dumps(
                recommendations,
                ensure_ascii=False,
                default=str
            )

        # ---------------------------------
        # RUN REMEDIATION AGENT
        # ---------------------------------

        findings_with_remediation = self.generate_remediations(
            findings=enriched_findings,
            source_code=source_code,
            rag_context=rag_context
        )

        # ---------------------------------
        # GENERATE SEVERITY SUMMARY
        # ---------------------------------

        severity_summary = generate_severity_summary(
            findings_with_remediation
        )

        # ---------------------------------
        # DETERMINE INSPECTION STATUS
        # ---------------------------------

        inspection_status = determine_inspection_status(
            code_result,
            security_result
        )

        return {
            "status": inspection_status,

            "language": language,

            "code_analysis": code_result,

            "security_analysis": security_result,

            "code_analysis_status": code_result.get(
                "status",
                "unknown"
            ),

            "security_analysis_status": security_result.get(
                "status",
                "unknown"
            ),

            "total_findings": len(
                findings_with_remediation
            ),

            "severity_summary": severity_summary,

            # Original RAG-enriched findings
            "findings": enriched_findings,

            # Findings with remediation attached
            "findings_with_remediation": findings_with_remediation,

            "recommendations": recommendations
        }

    # -------------------------------------
    # GENERATE REMEDIATIONS
    # -------------------------------------

    def generate_remediations(
        self,
        findings,
        source_code,
        rag_context=""
    ):

        remediation_results = []

        findings_with_remediation = []

        for finding in findings:

            updated_finding = copy.deepcopy(finding)

            try:

                result = self.remediation_agent.generate_remediation(
                    finding=finding,
                    code_snippet=source_code,
                    rag_context=rag_context
                )

                if isinstance(result, dict):

                    # Store the complete remediation response
                    updated_finding["remediation"] = result

                    # Map Remediation Agent fields to common finding fields
                    field_mapping = {
                        "recommended_solution": "recommendation",
                        "corrected_code": "corrected_code",
                        "best_practices": "best_practices",
                        "correction_explanation": "explanation",
                        "root_cause": "root_cause",
                        "vulnerability_description": "remediation_description",
                        "owasp_reference": "remediation_owasp_reference"
                    }

                    for source_field, target_field in field_mapping.items():

                        value = result.get(source_field)

                        if value is not None:
                            updated_finding[target_field] = value

                    # Preserve remediation status
                    updated_finding["remediation_status"] = result.get(
                        "status",
                        "unknown"
                    )

                elif isinstance(result, str):

                    updated_finding["recommendation"] = result

                    updated_finding["remediation"] = {
                        "recommendation": result
                    }

                else:

                    updated_finding["remediation"] = {}

                remediation_results.append(result)

            except Exception as error:

                logger.exception(
                    "Remediation failed for finding: %s",
                    finding.get("issue_type", "Unknown")
                    if isinstance(finding, dict)
                    else "Unknown"
                )

                updated_finding["remediation"] = {
                    "status": "error",
                    "message": str(error)
                }

                remediation_results.append({
                    "status": "error",
                    "message": str(error)
                })

            findings_with_remediation.append(
                updated_finding
            )

        return findings_with_remediation

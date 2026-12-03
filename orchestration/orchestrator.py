
from concurrent.futures import ThreadPoolExecutor

from agents.code_analysis_agent import CodeAnalysisAgent
from agents.java_analysis_agent import JavaCodeAnalysisAgent
from agents.security_vulnerability_agent import SecurityAnalysisAgent

from orchestration.rag_enricher import RAGEnricher

from orchestration.result_merger import (
    merge_findings,
    generate_severity_summary
)


class InspectionOrchestrator:

    def __init__(self):

        # Initialize Python and Java quality agents.
        self.code_agent = CodeAnalysisAgent()
        self.java_code_agent = JavaCodeAnalysisAgent()

        # Initialize RAG enricher.
        self.rag_enricher = RAGEnricher()


    def inspect(self, file_path, language):

        language = language.lower().strip()

        if language not in ["python", "java"]:
            return {
                "status": "error",
                "message": "Unsupported programming language."
            }

        # -----------------------------------------
        # SELECT QUALITY ANALYSIS AGENT
        # -----------------------------------------

        if language == "java":

            quality_agent = self.java_code_agent

            default_quality_agent_name = (
                "Java Code Analysis Agent"
            )

        else:

            quality_agent = self.code_agent

            default_quality_agent_name = (
                "Code Analysis Agent"
            )


        # -----------------------------------------
        # RUN QUALITY AND SECURITY AGENTS
        # IN PARALLEL
        # -----------------------------------------

        with ThreadPoolExecutor(max_workers=2) as executor:

            quality_task = executor.submit(
                quality_agent.analyze,
                file_path
            )

            security_task = executor.submit(
                SecurityAnalysisAgent,
                file_path,
                language
            )


            # -------------------------------------
            # COLLECT QUALITY ANALYSIS RESULTS
            # -------------------------------------

            try:

                code_result = quality_task.result()

                if not isinstance(code_result, dict):
                    raise ValueError(
                        "Quality agent returned an invalid result."
                    )

            except Exception as error:

                print("Quality Agent Error:", error)

                code_result = {
                    "agent": default_quality_agent_name,
                    "status": "error",
                    "issues": [],
                    "message": str(error)
                }


            # -------------------------------------
            # COLLECT SECURITY ANALYSIS RESULTS
            # -------------------------------------

            try:

                security_result = security_task.result()

                if not isinstance(security_result, dict):
                    raise ValueError(
                        "Security agent returned an invalid result."
                    )

            except Exception as error:

                print("Security Agent Error:", error)

                security_result = {
                    "agent": "Security Analysis Agent",
                    "status": "error",
                    "results": [],
                    "message": str(error)
                }


        # -----------------------------------------
        # EXTRACT FINDINGS
        # -----------------------------------------

        code_findings = code_result.get(
            "issues", []
        ) or []

        security_findings = security_result.get(
            "results", []
        ) or []


        # -----------------------------------------
        # ASSIGN AGENT NAMES
        # -----------------------------------------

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


        # -----------------------------------------
        # MERGE FINDINGS
        # -----------------------------------------

        merged_findings = merge_findings(
            code_findings,
            security_findings
        )


        # -----------------------------------------
        # RAG ENRICHMENT
        # -----------------------------------------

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

        except Exception as error:

            print("RAG Enrichment Error:", error)

            # Keep scanner findings even if RAG fails.
            enriched_findings = merged_findings

            recommendations = []


        # -----------------------------------------
        # GENERATE SEVERITY SUMMARY
        # -----------------------------------------

        severity_summary = generate_severity_summary(
            enriched_findings
        )


        # -----------------------------------------
        # FINAL INSPECTION REPORT
        # -----------------------------------------

        return {

            "status": "success",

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

            "total_findings": len(enriched_findings),

            "severity_summary": severity_summary,

            "findings": enriched_findings,

            "recommendations": recommendations

        }

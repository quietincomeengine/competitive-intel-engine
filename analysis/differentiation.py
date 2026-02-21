from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile
from analysis.base import AnalysisModule, register_module


@register_module
class DifferentiationModule(AnalysisModule):
    module_id = "A7"
    section_title = "Competitive Differentiation Matrix"
    prompt_template = "p7_differentiation.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        # A7 depends on A1-A5, compares across all competitors.
        competitor_data = []
        for profile in profiles:
            competitor_data.append(
                {
                    "company_name": profile.company_name,
                    "A1_output": prior_results.get("A1", AnalysisResult(
                        module_id="A1", section_title="", content_markdown="N/A"
                    )).content_markdown,
                    "A2_output": prior_results.get("A2", AnalysisResult(
                        module_id="A2", section_title="", content_markdown="N/A"
                    )).content_markdown,
                    "A3_output": prior_results.get("A3", AnalysisResult(
                        module_id="A3", section_title="", content_markdown="N/A"
                    )).content_markdown,
                }
            )

        return self._render_template(competitors=competitor_data, industry=industry)

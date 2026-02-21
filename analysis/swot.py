from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile
from analysis.base import AnalysisModule, register_module


@register_module
class SwotModule(AnalysisModule):
    module_id = "A6"
    section_title = "SWOT Analysis"
    prompt_template = "p6_swot.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        # A6 depends on A1-A5 outputs.
        prior_sections = []
        for profile in profiles:
            company_priors = {}
            for mid in ["A1", "A2", "A3", "A4", "A5"]:
                if mid in prior_results:
                    company_priors[mid] = prior_results[mid].content_markdown
            prior_sections.append(
                {
                    "company_name": profile.company_name,
                    "A1_output": company_priors.get("A1", "N/A"),
                    "A2_output": company_priors.get("A2", "N/A"),
                    "A3_output": company_priors.get("A3", "N/A"),
                    "A4_output": company_priors.get("A4", "N/A"),
                    "A5_output": company_priors.get("A5", "N/A"),
                }
            )

        return self._render_template(competitors=prior_sections)

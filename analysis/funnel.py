from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile
from analysis.base import AnalysisModule, register_module


@register_module
class FunnelModule(AnalysisModule):
    module_id = "A5"
    section_title = "Funnel Strategy Breakdown"
    prompt_template = "p5_funnel.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        sections = []
        for profile in profiles:
            full_content = self.get_all_content(profile)
            sections.append(
                {
                    "company_name": profile.company_name,
                    "full_site_content": full_content,
                }
            )

        return self._render_template(competitors=sections)

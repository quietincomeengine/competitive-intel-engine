from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile
from analysis.base import AnalysisModule, register_module


@register_module
class AudienceModule(AnalysisModule):
    module_id = "A4"
    section_title = "Target Audience Identification"
    prompt_template = "p4_audience.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        sections = []
        for profile in profiles:
            all_content = self.get_all_content(profile)
            sections.append(
                {
                    "company_name": profile.company_name,
                    "all_pages_content": all_content,
                }
            )

        return self._render_template(competitors=sections)

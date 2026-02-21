from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile, PageType
from analysis.base import AnalysisModule, register_module


@register_module
class MessagingModule(AnalysisModule):
    module_id = "A3"
    section_title = "Core Messaging & Value Proposition"
    prompt_template = "p3_messaging.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        sections = []
        for profile in profiles:
            homepage = self.get_page_content(profile, PageType.HOMEPAGE)
            sections.append(
                {
                    "company_name": profile.company_name,
                    "homepage_content": homepage,
                }
            )

        return self._render_template(competitors=sections)

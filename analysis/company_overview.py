from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile, PageType
from analysis.base import AnalysisModule, register_module


@register_module
class CompanyOverviewModule(AnalysisModule):
    module_id = "A1"
    section_title = "Company Overview"
    prompt_template = "p1_overview.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        sections = []
        for profile in profiles:
            homepage = self.get_page_content(profile, PageType.HOMEPAGE)
            about = self.get_page_content(profile, PageType.ABOUT)
            sections.append(
                {
                    "company_name": profile.company_name,
                    "homepage_content": homepage,
                    "about_page_content": about,
                }
            )

        return self._render_template(competitors=sections)

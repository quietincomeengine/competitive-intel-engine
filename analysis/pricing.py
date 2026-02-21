from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile, PageType
from analysis.base import AnalysisModule, register_module


@register_module
class PricingModule(AnalysisModule):
    module_id = "A2"
    section_title = "Pricing Model Analysis"
    prompt_template = "p2_pricing.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        sections = []
        for profile in profiles:
            pricing_content = self.get_page_content(profile, PageType.PRICING)
            sections.append(
                {
                    "company_name": profile.company_name,
                    "pricing_page_content": pricing_content,
                }
            )

        return self._render_template(competitors=sections, industry=industry)

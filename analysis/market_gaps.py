from __future__ import annotations

from api.schemas import AnalysisResult, CompetitorProfile
from analysis.base import AnalysisModule, register_module


@register_module
class MarketGapsModule(AnalysisModule):
    module_id = "A8"
    section_title = "Market Gaps & Strategic Opportunities"
    prompt_template = "p8_market_gaps.jinja2"

    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        # A8 depends on A6 (SWOT) and A7 (Differentiation Matrix).
        a6_output = prior_results.get("A6", AnalysisResult(
            module_id="A6", section_title="", content_markdown="N/A"
        )).content_markdown
        a7_output = prior_results.get("A7", AnalysisResult(
            module_id="A7", section_title="", content_markdown="N/A"
        )).content_markdown

        return self._render_template(
            A6_output=a6_output,
            A7_output=a7_output,
            industry=industry,
        )

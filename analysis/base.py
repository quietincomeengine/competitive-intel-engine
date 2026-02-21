from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path

import anthropic
from jinja2 import Environment, FileSystemLoader

from api.schemas import AnalysisResult, CompetitorProfile, PageType
from config.settings import get_settings

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

_jinja_env = Environment(
    loader=FileSystemLoader(str(PROMPTS_DIR)),
    keep_trailing_newline=True,
)


class AnalysisModule(ABC):
    """Base class for all analysis modules (A1-A8).

    Each module is stateless: it takes competitor profiles and prior
    results, calls the LLM with a rendered prompt template, and
    returns a structured AnalysisResult.
    """

    module_id: str
    section_title: str
    prompt_template: str  # filename in prompts/

    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = anthropic.Anthropic(api_key=self.settings.anthropic_api_key)

    def run(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> AnalysisResult:
        """Execute the analysis module and return structured results."""
        user_prompt = self.build_prompt(profiles, prior_results, industry)
        system_prompt = self._render_system_prompt(industry)

        logger.info("Running %s: %s", self.module_id, self.section_title)
        content = self._call_llm(system_prompt, user_prompt)

        sources = [p.url for p in profiles]
        return AnalysisResult(
            module_id=self.module_id,
            section_title=self.section_title,
            content_markdown=content,
            sources=sources,
        )

    @abstractmethod
    def build_prompt(
        self,
        profiles: list[CompetitorProfile],
        prior_results: dict[str, AnalysisResult],
        industry: str,
    ) -> str:
        """Build the user prompt for this analysis module."""

    def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """Call the Anthropic API and return the response text."""
        message = self.client.messages.create(
            model=self.settings.llm_model,
            max_tokens=self.settings.llm_max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return message.content[0].text

    @staticmethod
    def _render_system_prompt(industry: str) -> str:
        template = _jinja_env.get_template("system.jinja2")
        return template.render(industry=industry)

    def _render_template(self, **kwargs) -> str:
        template = _jinja_env.get_template(self.prompt_template)
        return template.render(**kwargs)

    @staticmethod
    def get_page_content(
        profile: CompetitorProfile, page_type: PageType
    ) -> str:
        """Extract markdown content for a specific page type."""
        for page in profile.pages_scraped:
            if page.page_type == page_type:
                return page.content_markdown
        return "[No content available for this page type]"

    @staticmethod
    def get_all_content(profile: CompetitorProfile) -> str:
        """Concatenate all page content for a profile."""
        sections = []
        for page in profile.pages_scraped:
            sections.append(
                f"## {page.page_type.value.upper()} ({page.url})\n\n"
                f"{page.content_markdown}"
            )
        return "\n\n---\n\n".join(sections)


# ── Module Registry ─────────────────────────────────────────────

_registry: dict[str, type[AnalysisModule]] = {}


def register_module(cls: type[AnalysisModule]) -> type[AnalysisModule]:
    """Decorator to register an analysis module."""
    _registry[cls.module_id] = cls
    return cls


def get_analysis_module(module_id: str) -> AnalysisModule:
    """Instantiate and return an analysis module by ID."""
    if module_id not in _registry:
        # Force import to trigger registration.
        _import_all_modules()
    if module_id not in _registry:
        raise ValueError(f"Unknown analysis module: {module_id}")
    return _registry[module_id]()


def _import_all_modules() -> None:
    """Import all analysis modules to trigger @register_module."""
    from analysis import (  # noqa: F401
        company_overview,
        pricing,
        messaging,
        audience,
        funnel,
        swot,
        differentiation,
        market_gaps,
    )

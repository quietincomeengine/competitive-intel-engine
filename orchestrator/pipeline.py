from __future__ import annotations

import logging
from typing import Optional

from api.schemas import (
    AnalysisResult,
    CompetitorProfile,
    ReportRequest,
    ReportStatus,
)
from orchestrator.state import ReportStateStore

logger = logging.getLogger(__name__)

# Dependency graph for analysis modules.
# A1-A5 run in parallel. A6 and A7 depend on A1-A5. A8 depends on A6+A7.
DEPENDENCY_GRAPH: dict[str, list[str]] = {
    "A1": [],
    "A2": [],
    "A3": [],
    "A4": [],
    "A5": [],
    "A6": ["A1", "A2", "A3", "A4", "A5"],
    "A7": ["A1", "A2", "A3", "A4", "A5"],
    "A8": ["A6", "A7"],
}

# Map module IDs to their section titles.
MODULE_TITLES: dict[str, str] = {
    "A1": "Company Overview",
    "A2": "Pricing Model Analysis",
    "A3": "Core Messaging & Value Proposition",
    "A4": "Target Audience Identification",
    "A5": "Funnel Strategy Breakdown",
    "A6": "SWOT Analysis",
    "A7": "Competitive Differentiation Matrix",
    "A8": "Market Gaps & Strategic Opportunities",
}


class Pipeline:
    """Orchestrates the full report generation pipeline.

    Stages:
        1. Scrape competitor URLs (parallel)
        2. Normalize scraped data into CompetitorProfiles
        3. Run analysis modules respecting the dependency graph
        4. Synthesize and tag confidence levels
        5. Render final report
    """

    def __init__(self) -> None:
        self.state_store = ReportStateStore()

    def submit(self, report_id: str, request: ReportRequest) -> None:
        """Submit the pipeline for async execution via Celery."""
        from orchestrator.tasks import celery_app

        task = celery_app.send_task(
            "pipeline.run",
            args=[report_id, request.model_dump(mode="json")],
        )

    def resolve_execution_order(self) -> list[list[str]]:
        """Return modules grouped into parallel execution waves.

        Returns a list of waves. All modules within a wave can run
        concurrently. Waves must execute sequentially.
        """
        resolved: set[str] = set()
        waves: list[list[str]] = []

        remaining = set(DEPENDENCY_GRAPH.keys())
        while remaining:
            wave = [
                m
                for m in sorted(remaining)
                if all(dep in resolved for dep in DEPENDENCY_GRAPH[m])
            ]
            if not wave:
                raise RuntimeError(
                    f"Circular dependency detected. Remaining: {remaining}"
                )
            waves.append(wave)
            resolved.update(wave)
            remaining -= set(wave)

        return waves


def run_pipeline_task(report_id: str, request_data: dict) -> None:
    """Main task that drives the full pipeline.

    Registered as a Celery task at worker startup via orchestrator/tasks.py.
    Can also be called directly for testing or synchronous execution.
    """
    from scraping.fetcher import Fetcher
    from scraping.parser import Parser
    from analysis.base import get_analysis_module
    from rendering.markdown import MarkdownRenderer

    state = ReportStateStore()
    request = ReportRequest(**request_data)
    pipeline = Pipeline()

    try:
        # ── Stage 1: Scrape ──────────────────────────────────────
        state.update_status(report_id, ReportStatus.SCRAPING)
        fetcher = Fetcher()
        parser = Parser()

        profiles: list[CompetitorProfile] = []
        for url in request.competitor_urls:
            state.add_stage_progress(
                report_id, f"scrape:{url}", ReportStatus.SCRAPING
            )
            raw_pages = fetcher.fetch_competitor(str(url))
            profile = parser.build_profile(str(url), raw_pages)
            profiles.append(profile)
            state.add_stage_progress(
                report_id, f"scrape:{url}", ReportStatus.COMPLETED
            )

        # ── Stage 3: Analyze ─────────────────────────────────────
        state.update_status(report_id, ReportStatus.ANALYZING)
        results: dict[str, AnalysisResult] = {}
        waves = pipeline.resolve_execution_order()

        for wave in waves:
            for module_id in wave:
                state.add_stage_progress(
                    report_id, f"analyze:{module_id}", ReportStatus.ANALYZING
                )
                module = get_analysis_module(module_id)
                result = module.run(
                    profiles=profiles,
                    prior_results=results,
                    industry=request.industry,
                )
                results[module_id] = result
                state.add_stage_progress(
                    report_id, f"analyze:{module_id}", ReportStatus.COMPLETED
                )

        # ── Stage 4 & 5: Synthesize + Render ─────────────────────
        state.update_status(report_id, ReportStatus.RENDERING)
        renderer = MarkdownRenderer()
        output_path = renderer.render(report_id, request, results)
        state.set_output_path(report_id, output_path)

        state.update_status(report_id, ReportStatus.COMPLETED)
        logger.info("Report %s completed: %s", report_id, output_path)

    except Exception as exc:
        logger.exception("Pipeline failed for report %s", report_id)
        state.update_status(report_id, ReportStatus.FAILED)
        state.add_stage_progress(
            report_id, "pipeline", ReportStatus.FAILED, error=str(exc)
        )

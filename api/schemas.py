from __future__ import annotations

import uuid
from datetime import UTC, datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


# ── Request Models ──────────────────────────────────────────────


class OutputFormat(str, Enum):
    MARKDOWN = "markdown"
    PDF = "pdf"
    JSON = "json"


class ReportSection(str, Enum):
    ALL = "all"
    OVERVIEW = "overview"
    PRICING = "pricing"
    MESSAGING = "messaging"
    AUDIENCE = "audience"
    FUNNEL = "funnel"
    SWOT = "swot"
    DIFFERENTIATION = "differentiation"
    MARKET_GAPS = "market_gaps"


class ReportOptions(BaseModel):
    sections: list[ReportSection] = Field(default=[ReportSection.ALL])
    output_format: OutputFormat = Field(default=OutputFormat.MARKDOWN)


class ReportRequest(BaseModel):
    company_name: str = Field(..., min_length=1, max_length=200)
    industry: str = Field(..., min_length=1, max_length=200)
    competitor_urls: list[HttpUrl] = Field(..., min_length=1, max_length=5)
    options: ReportOptions = Field(default_factory=ReportOptions)


# ── Response Models ─────────────────────────────────────────────


class ReportStatus(str, Enum):
    QUEUED = "queued"
    SCRAPING = "scraping"
    ANALYZING = "analyzing"
    SYNTHESIZING = "synthesizing"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"


class StageProgress(BaseModel):
    stage: str
    status: ReportStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class ReportResponse(BaseModel):
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: ReportStatus = ReportStatus.QUEUED
    estimated_steps: int = 12
    poll_url: str = ""

    def model_post_init(self, __context) -> None:
        if not self.poll_url:
            self.poll_url = f"/reports/{self.report_id}/status"


class ReportStatusResponse(BaseModel):
    report_id: str
    status: ReportStatus
    progress: list[StageProgress] = []
    result_url: Optional[str] = None
    error: Optional[str] = None


# ── Data Models ─────────────────────────────────────────────────


class PageType(str, Enum):
    HOMEPAGE = "homepage"
    PRICING = "pricing"
    ABOUT = "about"
    BLOG = "blog"
    FEATURES = "features"
    OTHER = "other"


class ScrapedPage(BaseModel):
    page_type: PageType
    url: str
    content_markdown: str
    meta: dict = Field(default_factory=dict)


class CompetitorProfile(BaseModel):
    company_name: str
    url: str
    pages_scraped: list[ScrapedPage] = []
    scraped_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ConfidenceLevel(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class AnalysisResult(BaseModel):
    module_id: str
    section_title: str
    content_markdown: str
    sources: list[str] = []
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM

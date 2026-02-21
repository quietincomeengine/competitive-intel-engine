from __future__ import annotations

import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Optional

from api.schemas import (
    ReportRequest,
    ReportStatus,
    ReportStatusResponse,
    StageProgress,
)

logger = logging.getLogger(__name__)

# In-memory store for development. Swap to Redis/Postgres for production.
_store: dict[str, dict] = {}


class ReportStateStore:
    """Manages report lifecycle state.

    Uses an in-memory dict for development. Replace the backing store
    with Redis or Postgres for production deployments.
    """

    def create(self, report_id: str, request: ReportRequest) -> None:
        _store[report_id] = {
            "request": request,
            "status": ReportStatus.QUEUED,
            "progress": [],
            "output_path": None,
            "error": None,
            "created_at": datetime.now(UTC),
        }

    def get(self, report_id: str) -> Optional[ReportStatusResponse]:
        entry = _store.get(report_id)
        if entry is None:
            return None
        return ReportStatusResponse(
            report_id=report_id,
            status=entry["status"],
            progress=entry["progress"],
            result_url=(
                f"/reports/{report_id}/download"
                if entry["status"] == ReportStatus.COMPLETED
                else None
            ),
            error=entry.get("error"),
        )

    def update_status(self, report_id: str, status: ReportStatus) -> None:
        if report_id in _store:
            _store[report_id]["status"] = status
            logger.info("Report %s -> %s", report_id, status.value)

    def add_stage_progress(
        self,
        report_id: str,
        stage: str,
        status: ReportStatus,
        error: Optional[str] = None,
    ) -> None:
        if report_id not in _store:
            return
        _store[report_id]["progress"].append(
            StageProgress(
                stage=stage,
                status=status,
                started_at=datetime.now(UTC),
                completed_at=(
                    datetime.now(UTC)
                    if status in (ReportStatus.COMPLETED, ReportStatus.FAILED)
                    else None
                ),
                error=error,
            )
        )

    def set_output_path(self, report_id: str, path: str) -> None:
        if report_id in _store:
            _store[report_id]["output_path"] = path

    def get_output_path(self, report_id: str) -> Optional[str]:
        entry = _store.get(report_id)
        if entry is None:
            return None
        return entry.get("output_path")

    def get_request(self, report_id: str) -> Optional[ReportRequest]:
        entry = _store.get(report_id)
        if entry is None:
            return None
        return entry.get("request")

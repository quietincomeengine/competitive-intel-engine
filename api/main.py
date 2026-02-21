from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from api.schemas import (
    ReportRequest,
    ReportResponse,
    ReportStatus,
    ReportStatusResponse,
)
from orchestrator.pipeline import Pipeline
from orchestrator.state import ReportStateStore

app = FastAPI(
    title="Competitive Intelligence Engine",
    version="0.1.0",
)

state_store = ReportStateStore()


@app.post("/reports/generate", response_model=ReportResponse)
async def generate_report(request: ReportRequest):
    """Queue a new competitive intelligence report for generation."""
    response = ReportResponse()
    state_store.create(response.report_id, request)

    pipeline = Pipeline()
    pipeline.submit(response.report_id, request)

    return response


@app.get("/reports/{report_id}/status", response_model=ReportStatusResponse)
async def get_report_status(report_id: str):
    """Poll the status of a report being generated."""
    state = state_store.get(report_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return state


@app.get("/reports/{report_id}/download")
async def download_report(report_id: str):
    """Download the completed report file."""
    state = state_store.get(report_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Report not found")
    if state.status != ReportStatus.COMPLETED:
        raise HTTPException(status_code=409, detail="Report not yet completed")

    file_path = state_store.get_output_path(report_id)
    if file_path is None:
        raise HTTPException(status_code=500, detail="Report file missing")

    return FileResponse(
        path=file_path,
        filename=f"report-{report_id}.md",
        media_type="text/markdown",
    )


@app.get("/health")
async def health():
    return {"status": "ok"}

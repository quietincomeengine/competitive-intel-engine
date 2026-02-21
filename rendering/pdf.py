from __future__ import annotations

import logging
from pathlib import Path

import markdown
from weasyprint import HTML

logger = logging.getLogger(__name__)

CSS_PATH = Path(__file__).resolve().parent / "templates" / "report.css"


class PdfRenderer:
    """Converts a markdown report file to a styled PDF."""

    def render(self, markdown_path: str) -> str:
        """Convert markdown file to PDF. Returns the PDF file path."""
        md_path = Path(markdown_path)
        pdf_path = md_path.with_suffix(".pdf")

        md_content = md_path.read_text(encoding="utf-8")
        html_body = markdown.markdown(
            md_content,
            extensions=["tables", "fenced_code", "toc"],
        )

        css = ""
        if CSS_PATH.exists():
            css = CSS_PATH.read_text(encoding="utf-8")

        full_html = (
            f"<!DOCTYPE html>\n"
            f"<html><head><style>{css}</style></head>\n"
            f"<body>{html_body}</body></html>"
        )

        HTML(string=full_html).write_pdf(str(pdf_path))
        logger.info("PDF written to %s", pdf_path)
        return str(pdf_path)

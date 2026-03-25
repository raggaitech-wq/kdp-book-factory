from __future__ import annotations

from pathlib import Path
from typing import Any

from app.agents.blueprint_agent import generate_blueprint
from app.agents.content_agent import generate_pages
from app.agents.metadata_agent import generate_metadata
from app.agents.qa_agent import run_qa
from app.core.schemas import Blueprint, BookBrief, PageSpec, QAReport
from app.services.export_packager import export_project
from app.services.revision_service import get_approved_pages, get_pages_for_revision


def build_blueprint(book_brief: BookBrief) -> Blueprint:
    return generate_blueprint(book_brief)


def build_pages(book_brief: BookBrief, blueprint: Blueprint | None = None) -> list[PageSpec]:
    if blueprint is None:
        blueprint = build_blueprint(book_brief)
    return generate_pages(book_brief, blueprint)


def build_qa_report(
    book_brief: BookBrief,
    blueprint: Blueprint | None = None,
    pages: list[PageSpec] | None = None,
) -> QAReport:
    if blueprint is None:
        blueprint = build_blueprint(book_brief)
    if pages is None:
        pages = build_pages(book_brief, blueprint)
    return run_qa(book_brief.project_name, blueprint, pages)


def run_book_pipeline(
    book_brief: BookBrief,
    source_brief_path: str | Path | None = None,
) -> dict[str, Any]:
    blueprint = build_blueprint(book_brief)
    pages = build_pages(book_brief, blueprint)
    qa_report = build_qa_report(book_brief, blueprint, pages)
    metadata = generate_metadata(book_brief)
    approved_pages = get_approved_pages(pages, qa_report)
    revision_pages = get_pages_for_revision(pages, qa_report)

    export_dir = export_project(
        book_brief=book_brief,
        blueprint=blueprint,
        pages=approved_pages or pages,
        qa_report=qa_report,
        source_brief_path=source_brief_path,
    )

    return {
        "project_name": book_brief.project_name,
        "blueprint": blueprint,
        "pages": pages,
        "qa_report": qa_report,
        "metadata": metadata,
        "approved_pages": approved_pages,
        "revision_pages": revision_pages,
        "export_dir": str(export_dir),
    }

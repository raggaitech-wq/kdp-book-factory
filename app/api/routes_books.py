from __future__ import annotations

from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.core.schemas import Blueprint, BookBrief, PageSpec, QAReport
from app.services.orchestration import build_blueprint, build_pages, build_qa_report, run_book_pipeline


router = APIRouter(prefix="/books", tags=["books"])


class BooksPagesRequest(BaseModel):
    book_brief: BookBrief
    blueprint: Optional[Blueprint] = None


class BooksQARequest(BaseModel):
    book_brief: BookBrief
    blueprint: Optional[Blueprint] = None
    pages: Optional[list[PageSpec]] = None


class BooksRunRequest(BaseModel):
    book_brief: BookBrief
    source_brief_path: Optional[str] = None


@router.post("/blueprint")
def create_blueprint(book_brief: BookBrief) -> dict:
    blueprint = build_blueprint(book_brief)
    return blueprint.model_dump()


@router.post("/pages")
def create_pages(request: BooksPagesRequest) -> dict:
    pages = build_pages(request.book_brief, request.blueprint)
    return {
        "project_name": request.book_brief.project_name,
        "page_count": len(pages),
        "pages": [page.model_dump() for page in pages],
    }


@router.post("/qa")
def create_qa_report(request: BooksQARequest) -> dict:
    qa_report = build_qa_report(
        book_brief=request.book_brief,
        blueprint=request.blueprint,
        pages=request.pages,
    )
    return qa_report.model_dump()


@router.post("/run")
def run_book(request: BooksRunRequest) -> dict:
    result = run_book_pipeline(
        book_brief=request.book_brief,
        source_brief_path=request.source_brief_path,
    )
    return {
        "project_name": result["project_name"],
        "export_dir": result["export_dir"],
        "qa_report": result["qa_report"].model_dump(),
        "metadata": result["metadata"].model_dump(),
        "approved_page_count": len(result["approved_pages"]),
        "revision_page_count": len(result["revision_pages"]),
    }

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.services.preview_generation import build_page_preview_context
from app.services.review_service import (
    get_final_approval,
    get_metadata_review,
    get_page_review,
    get_project_detail,
    list_projects,
)


router = APIRouter(prefix="/review", tags=["review"])
templates = Jinja2Templates(directory=str(Path("app/templates")))


@router.get("/projects", response_class=HTMLResponse)
def review_projects(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "review/projects.html",
        {"request": request, "projects": list_projects()},
    )


@router.get("/projects/{project_name}", response_class=HTMLResponse)
def review_project_detail(request: Request, project_name: str) -> HTMLResponse:
    project = get_project_detail(project_name)
    return templates.TemplateResponse(
        request,
        "review/project_detail.html",
        {"request": request, **project},
    )


@router.get("/projects/{project_name}/pages/{page_number}", response_class=HTMLResponse)
def review_page(request: Request, project_name: str, page_number: int) -> HTMLResponse:
    review_payload = get_page_review(project_name, page_number)
    preview = build_page_preview_context(project_name, review_payload["page"], review_payload["total_pages"])
    return templates.TemplateResponse(
        request,
        "review/page_review.html",
        {"request": request, **review_payload, **preview},
    )


@router.get("/projects/{project_name}/metadata", response_class=HTMLResponse)
def review_metadata(request: Request, project_name: str) -> HTMLResponse:
    payload = get_metadata_review(project_name)
    return templates.TemplateResponse(
        request,
        "review/metadata_editor.html",
        {"request": request, **payload},
    )


@router.get("/projects/{project_name}/final-approval", response_class=HTMLResponse)
def final_approval(request: Request, project_name: str) -> HTMLResponse:
    payload = get_final_approval(project_name)
    return templates.TemplateResponse(
        request,
        "review/final_approval.html",
        {"request": request, **payload},
    )

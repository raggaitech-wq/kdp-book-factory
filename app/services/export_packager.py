from __future__ import annotations

import json
import shutil
from pathlib import Path

from app.agents.metadata_agent import generate_metadata
from app.book_profiles import get_book_profile
from app.core.config import settings
from app.core.schemas import Blueprint, BookBrief, PageSpec, QAReport
from app.renderers.cover_renderer import build_kdp_cover_spec, render_cover_pdf
from app.renderers.layout_utils import build_kdp_interior_spec
from app.renderers.pdf_renderer import render_pdf
from app.services.disclosure import build_disclosure
from app.services.rights_checklist import build_rights_checklist
from app.services.source_manifest import build_source_manifest


def _write_json(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _build_listing_copy(book_brief: BookBrief, metadata: object, qa_report: QAReport) -> str:
    return "\n".join(
        [
            f"Title: {metadata.title}",
            f"Subtitle: {metadata.subtitle or ''}",
            "",
            "Description:",
            metadata.description,
            "",
            f"Audience: {book_brief.audience}",
            f"Trim Size: {book_brief.trim_size}",
            f"Page Count Target: {book_brief.page_target}",
            f"QA Score: {qa_report.score}/100",
            "",
            "Keywords:",
            ", ".join(metadata.keywords),
        ]
    ).strip()


def export_project(
    book_brief: BookBrief,
    blueprint: Blueprint,
    pages: list[PageSpec],
    qa_report: QAReport,
    source_brief_path: str | Path | None,
) -> Path:
    export_dir = Path(settings.EXPORT_BASE_PATH) / book_brief.project_name
    export_dir.mkdir(parents=True, exist_ok=True)

    profile = get_book_profile(book_brief)
    metadata = generate_metadata(book_brief)
    disclosure = build_disclosure(book_brief)
    rights_checklist = build_rights_checklist(book_brief)
    cover_spec = build_kdp_cover_spec(book_brief, max(len(pages), book_brief.page_target))
    interior_spec = build_kdp_interior_spec(len(pages))

    interior_pdf_path = render_pdf(pages, export_dir / "interior.pdf")
    cover_output_path = export_dir / "cover_full.pdf"
    approved_cover_path = Path(profile.approved_cover_asset) if profile.approved_cover_asset else None
    if approved_cover_path is not None and approved_cover_path.exists():
        shutil.copyfile(approved_cover_path, cover_output_path)
        cover_pdf_path = cover_output_path
    else:
        cover_pdf_path = render_cover_pdf(
            book_brief=book_brief,
            metadata=metadata,
            output_path=cover_output_path,
            page_count=cover_spec.page_count,
        )

    metadata_path = export_dir / "metadata.json"
    qa_report_path = export_dir / "qa_report.json"
    disclosure_path = export_dir / "disclosure.json"
    rights_checklist_path = export_dir / "rights_checklist.json"
    listing_copy_path = export_dir / "listing_copy.txt"
    blueprint_path = export_dir / "blueprint.json"
    pages_path = export_dir / "pages.json"
    book_brief_path = export_dir / "book_brief.json"

    _write_json(metadata_path, metadata.model_dump())
    _write_json(qa_report_path, qa_report.model_dump())
    _write_json(disclosure_path, disclosure)
    _write_json(rights_checklist_path, rights_checklist)
    _write_json(export_dir / "kdp_upload_notes.json", cover_spec.__dict__)
    _write_json(export_dir / "kdp_interior_notes.json", interior_spec.__dict__)
    _write_json(blueprint_path, blueprint.model_dump())
    _write_json(
        pages_path,
        {"project_name": book_brief.project_name, "pages": [page.model_dump() for page in pages]},
    )
    _write_json(book_brief_path, book_brief.model_dump())

    source_brief_path = Path(source_brief_path) if source_brief_path is not None else None
    if source_brief_path is not None and source_brief_path.exists():
        shutil.copyfile(source_brief_path, export_dir / source_brief_path.name)

    source_manifest = build_source_manifest(
        project_name=book_brief.project_name,
        source_files=[book_brief_path, blueprint_path, pages_path],
    )
    _write_json(export_dir / "source_manifest.json", source_manifest)

    listing_copy_path.write_text(
        _build_listing_copy(book_brief, metadata, qa_report),
        encoding="utf-8",
    )

    if not interior_pdf_path.exists():
        raise ValueError("interior PDF was not created")
    if not cover_pdf_path.exists():
        raise ValueError("cover PDF was not created")

    return export_dir

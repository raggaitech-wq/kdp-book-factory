from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import settings


def _export_root() -> Path:
    return Path(settings.EXPORT_BASE_PATH)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _find_project_dir(project_name: str) -> Path:
    for metadata_path in _export_root().rglob("metadata.json"):
        candidate = metadata_path.parent
        if candidate.name == project_name:
            return candidate
    raise FileNotFoundError(f"Project export not found: {project_name}")


def list_projects() -> list[dict[str, Any]]:
    projects: list[dict[str, Any]] = []

    for metadata_path in sorted(_export_root().rglob("metadata.json")):
        project_dir = metadata_path.parent
        qa_path = project_dir / "qa_report.json"
        metadata = _load_json(metadata_path)
        qa_report = _load_json(qa_path) if qa_path.exists() else {}

        projects.append(
            {
                "project_name": project_dir.name,
                "title": metadata.get("title", project_dir.name),
                "qa_score": qa_report.get("score"),
                "qa_status": qa_report.get("overall_status"),
                "path": str(project_dir),
            }
        )

    return projects


def get_project_detail(project_name: str) -> dict[str, Any]:
    project_dir = _find_project_dir(project_name)
    metadata = _load_json(project_dir / "metadata.json")
    qa_report = _load_json(project_dir / "qa_report.json")
    pages_payload = _load_json(project_dir / "pages.json")
    disclosure = _load_json(project_dir / "disclosure.json")
    rights = _load_json(project_dir / "rights_checklist.json")

    return {
        "project_name": project_name,
        "project_dir": str(project_dir),
        "metadata": metadata,
        "qa_report": qa_report,
        "pages": pages_payload.get("pages", []),
        "page_count": len(pages_payload.get("pages", [])),
        "disclosure": disclosure,
        "rights_checklist": rights,
    }


def get_page_review(project_name: str, page_number: int) -> dict[str, Any]:
    project = get_project_detail(project_name)
    page = next(page for page in project["pages"] if page["page_number"] == page_number)
    return {
        "project_name": project_name,
        "page": page,
        "page_number": page_number,
        "total_pages": project["page_count"],
        "qa_report": project["qa_report"],
    }


def get_metadata_review(project_name: str) -> dict[str, Any]:
    project = get_project_detail(project_name)
    return {
        "project_name": project_name,
        "metadata": project["metadata"],
        "qa_report": project["qa_report"],
    }


def get_final_approval(project_name: str) -> dict[str, Any]:
    project = get_project_detail(project_name)
    return {
        "project_name": project_name,
        "metadata": project["metadata"],
        "qa_report": project["qa_report"],
        "page_count": project["page_count"],
        "disclosure": project["disclosure"],
        "rights_checklist": project["rights_checklist"],
    }

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.main import app
from app.core.config import settings
from app.core.schemas import BookBrief
from app.services.orchestration import run_book_pipeline
from app.services.review_service import get_final_approval, get_metadata_review, get_page_review, list_projects


client = TestClient(app)


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def ensure_review_export() -> str:
    book_brief = load_sample_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_review"
    run_book_pipeline(book_brief)
    return book_brief.project_name


def test_review_service_reads_projects_from_exports() -> None:
    project_name = ensure_review_export()

    projects = list_projects()

    assert any(project["project_name"] == project_name for project in projects)


def test_review_service_loads_project_views() -> None:
    project_name = ensure_review_export()

    page_review = get_page_review(project_name, 1)
    metadata_review = get_metadata_review(project_name)
    final_approval = get_final_approval(project_name)

    assert page_review["page"]["page_number"] == 1
    assert metadata_review["metadata"]["title"] == "Self-Reflection Journal for Adults"
    assert final_approval["qa_report"]["score"] == 100


def test_review_dashboard_routes_render_html_pages() -> None:
    project_name = ensure_review_export()

    projects_response = client.get("/review/projects")
    detail_response = client.get(f"/review/projects/{project_name}")
    page_response = client.get(f"/review/projects/{project_name}/pages/1")
    metadata_response = client.get(f"/review/projects/{project_name}/metadata")
    final_response = client.get(f"/review/projects/{project_name}/final-approval")

    assert projects_response.status_code == 200
    assert "Review Projects" in projects_response.text
    assert detail_response.status_code == 200
    assert project_name in detail_response.text
    assert page_response.status_code == 200
    assert "Page 1 Review" in page_response.text
    assert metadata_response.status_code == 200
    assert "Metadata Editor" in metadata_response.text
    assert final_response.status_code == 200
    assert "Final Approval" in final_response.text

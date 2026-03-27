import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.main import app
from app.core.config import settings
from app.core.schemas import BookBrief
from app.services.orchestration import build_blueprint, build_pages, build_qa_report, run_book_pipeline


client = TestClient(app)


def load_sample_brief() -> tuple[BookBrief, dict]:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    payload = json.loads(sample_path.read_text())
    return BookBrief.model_validate(payload), payload


def load_adhd_brief() -> tuple[BookBrief, dict]:
    sample_path = Path("data/samples/book_brief.adhd_planner_v1.json")
    payload = json.loads(sample_path.read_text())
    return BookBrief.model_validate(payload), payload


def load_declutter_brief() -> tuple[BookBrief, dict]:
    sample_path = Path("data/samples/book_brief.dopamine_declutter_v1.json")
    payload = json.loads(sample_path.read_text())
    return BookBrief.model_validate(payload), payload


def load_adhd_declutter_brief() -> tuple[BookBrief, dict]:
    sample_path = Path("data/samples/book_brief.adhd_decluttering_mastery_v1.json")
    payload = json.loads(sample_path.read_text())
    return BookBrief.model_validate(payload), payload


def test_run_book_pipeline_returns_expected_outputs() -> None:
    book_brief, _ = load_sample_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_orchestration"

    result = run_book_pipeline(book_brief)

    assert result["project_name"] == book_brief.project_name
    assert result["blueprint"].total_pages == 100
    assert len(result["pages"]) == 100
    assert result["qa_report"].project_name == book_brief.project_name
    assert Path(result["export_dir"]).exists()


def test_orchestration_builders_work_step_by_step() -> None:
    book_brief, _ = load_sample_brief()

    blueprint = build_blueprint(book_brief)
    pages = build_pages(book_brief, blueprint)
    qa_report = build_qa_report(book_brief, blueprint, pages)

    assert blueprint.project_name == book_brief.project_name
    assert len(pages) == blueprint.total_pages
    assert qa_report.score == 100


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_books_endpoints_return_generated_outputs() -> None:
    _, payload = load_sample_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_api"

    blueprint_response = client.post("/books/blueprint", json=payload)
    assert blueprint_response.status_code == 200
    blueprint = blueprint_response.json()
    assert blueprint["project_name"] == payload["project_name"]

    pages_response = client.post("/books/pages", json={"book_brief": payload, "blueprint": blueprint})
    assert pages_response.status_code == 200
    pages_payload = pages_response.json()
    assert pages_payload["page_count"] == 100

    qa_response = client.post(
        "/books/qa",
        json={
            "book_brief": payload,
            "blueprint": blueprint,
            "pages": pages_payload["pages"],
        },
    )
    assert qa_response.status_code == 200
    assert qa_response.json()["score"] == 100

    run_response = client.post("/books/run", json={"book_brief": payload})
    assert run_response.status_code == 200
    run_payload = run_response.json()
    assert run_payload["project_name"] == payload["project_name"]
    assert "export_dir" in run_payload


def test_run_book_pipeline_supports_adhd_profile() -> None:
    book_brief, payload = load_adhd_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_orchestration_adhd"

    result = run_book_pipeline(book_brief)

    assert result["project_name"] == book_brief.project_name
    assert result["blueprint"].total_pages == 110
    assert len(result["pages"]) == 110
    assert Path(result["export_dir"]).exists()

    run_response = client.post("/books/run", json={"book_brief": payload})
    assert run_response.status_code == 200
    assert run_response.json()["project_name"] == payload["project_name"]


def test_run_book_pipeline_supports_dopamine_declutter_profile() -> None:
    book_brief, payload = load_declutter_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_orchestration_declutter"

    result = run_book_pipeline(book_brief)

    assert result["project_name"] == book_brief.project_name
    assert result["blueprint"].total_pages == 100
    assert len(result["pages"]) == 100
    assert Path(result["export_dir"]).exists()

    run_response = client.post("/books/run", json={"book_brief": payload})
    assert run_response.status_code == 200
    assert run_response.json()["project_name"] == payload["project_name"]


def test_run_book_pipeline_supports_adhd_decluttering_mastery_profile() -> None:
    book_brief, payload = load_adhd_declutter_brief()
    settings.EXPORT_BASE_PATH = "data/exports/test_orchestration_adhd_declutter"

    result = run_book_pipeline(book_brief)

    assert result["project_name"] == book_brief.project_name
    assert result["blueprint"].total_pages == 100
    assert len(result["pages"]) == 100
    assert Path(result["export_dir"]).exists()

    run_response = client.post("/books/run", json={"book_brief": payload})
    assert run_response.status_code == 200
    assert run_response.json()["project_name"] == payload["project_name"]

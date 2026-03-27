import json
from pathlib import Path

from app.agents.blueprint_agent import generate_blueprint
from app.agents.content_agent import generate_pages
from app.agents.qa_agent import run_qa
from app.core.schemas import BookBrief
from app.services.export_packager import export_project


def load_sample_brief() -> tuple[BookBrief, Path]:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text())), sample_path


def load_adhd_brief() -> tuple[BookBrief, Path]:
    sample_path = Path("data/samples/book_brief.adhd_planner_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text())), sample_path


def test_export_project_writes_expected_package(monkeypatch) -> None:
    book_brief, source_path = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:3]
    qa_report = run_qa(book_brief.project_name, blueprint, pages)

    monkeypatch.setenv("EXPORT_BASE_PATH", "data/exports/test_exports")
    from app.core.config import settings

    settings.EXPORT_BASE_PATH = "data/exports/test_exports"

    export_dir = export_project(book_brief, blueprint, pages, qa_report, source_path)

    expected_files = {
        "interior.pdf",
        "cover_full.pdf",
        "metadata.json",
        "qa_report.json",
        "disclosure.json",
        "rights_checklist.json",
        "source_manifest.json",
        "kdp_upload_notes.json",
        "kdp_interior_notes.json",
        "listing_copy.txt",
        "book_brief.json",
        "blueprint.json",
        "pages.json",
        source_path.name,
    }

    assert export_dir.exists()
    assert expected_files.issubset({path.name for path in export_dir.iterdir()})


def test_export_project_writes_valid_json_artifacts(monkeypatch) -> None:
    book_brief, source_path = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:2]
    qa_report = run_qa(book_brief.project_name, blueprint, pages)

    monkeypatch.setenv("EXPORT_BASE_PATH", "data/exports/test_exports_json")
    from app.core.config import settings

    settings.EXPORT_BASE_PATH = "data/exports/test_exports_json"

    export_dir = export_project(book_brief, blueprint, pages, qa_report, source_path)

    metadata = json.loads((export_dir / "metadata.json").read_text())
    report = json.loads((export_dir / "qa_report.json").read_text())
    manifest = json.loads((export_dir / "source_manifest.json").read_text())
    upload_notes = json.loads((export_dir / "kdp_upload_notes.json").read_text())
    interior_notes = json.loads((export_dir / "kdp_interior_notes.json").read_text())

    assert metadata["title"] == "Self-Reflection Journal for Adults"
    assert report["project_name"] == book_brief.project_name
    assert manifest["project_name"] == book_brief.project_name
    assert len(manifest["source_files"]) == 3
    assert upload_notes["paper_type"] == "white"
    assert upload_notes["interior_ink"] == "black_and_white"
    assert interior_notes["trim_width_inches"] == 8.5
    assert interior_notes["trim_height_inches"] == 11.0
    assert interior_notes["margins_meet_kdp_minimums"] is True


def test_export_project_writes_listing_copy(monkeypatch) -> None:
    book_brief, source_path = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:2]
    qa_report = run_qa(book_brief.project_name, blueprint, pages)

    monkeypatch.setenv("EXPORT_BASE_PATH", "data/exports/test_exports_copy")
    from app.core.config import settings

    settings.EXPORT_BASE_PATH = "data/exports/test_exports_copy"

    export_dir = export_project(book_brief, blueprint, pages, qa_report, source_path)
    listing_copy = (export_dir / "listing_copy.txt").read_text()

    assert "Title: Self-Reflection Journal" in listing_copy
    assert "QA Score:" in listing_copy
    assert "Keywords:" in listing_copy


def test_export_project_supports_adhd_profile(monkeypatch) -> None:
    book_brief, source_path = load_adhd_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:4]
    qa_report = run_qa(book_brief.project_name, blueprint, pages)

    monkeypatch.setenv("EXPORT_BASE_PATH", "data/exports/test_exports_adhd")
    from app.core.config import settings

    settings.EXPORT_BASE_PATH = "data/exports/test_exports_adhd"

    export_dir = export_project(book_brief, blueprint, pages, qa_report, source_path)
    metadata = json.loads((export_dir / "metadata.json").read_text())
    listing_copy = (export_dir / "listing_copy.txt").read_text()

    assert metadata["title"] == "ADHD Daily Planner for Adults"
    assert "ADHD Daily Planner for Adults" in listing_copy
    assert (export_dir / source_path.name).exists()


def test_export_project_uses_approved_cover_asset_for_self_reflection(monkeypatch) -> None:
    book_brief, source_path = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:4]
    qa_report = run_qa(book_brief.project_name, blueprint, pages)

    approved_cover = Path("data/assets/covers/self_reflection_journal_cover_approved.pdf")
    assert approved_cover.exists()

    monkeypatch.setenv("EXPORT_BASE_PATH", "data/exports/test_exports_approved_cover")
    from app.core.config import settings

    settings.EXPORT_BASE_PATH = "data/exports/test_exports_approved_cover"

    export_dir = export_project(book_brief, blueprint, pages, qa_report, source_path)
    exported_cover = export_dir / "cover_full.pdf"

    assert exported_cover.exists()
    assert exported_cover.read_bytes() == approved_cover.read_bytes()

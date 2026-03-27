import json
from pathlib import Path
from uuid import uuid4

from app.agents.metadata_agent import generate_metadata
from app.core.schemas import BookBrief
from app.renderers.cover_renderer import render_cover_pdf, render_cover_preview
from pypdf import PdfReader


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def build_output_path(name: str) -> Path:
    output_dir = Path("data/exports/test_cover_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{name}-{uuid4().hex}.pdf"


def build_preview_path(name: str) -> Path:
    output_dir = Path("data/exports/test_cover_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{name}-{uuid4().hex}.png"


def test_render_cover_pdf_creates_non_empty_pdf_file() -> None:
    book_brief = load_sample_brief()
    metadata = generate_metadata(book_brief)
    output_path = build_output_path("journal-cover")

    result_path = render_cover_pdf(
        book_brief=book_brief,
        metadata=metadata,
        output_path=output_path,
        page_count=100,
    )

    assert result_path == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0
    assert output_path.read_bytes().startswith(b"%PDF")


def test_render_cover_pdf_does_not_include_mockup_guide_text() -> None:
    book_brief = load_sample_brief()
    metadata = generate_metadata(book_brief)
    output_path = build_output_path("journal-cover-production")

    render_cover_pdf(
        book_brief=book_brief,
        metadata=metadata,
        output_path=output_path,
        page_count=100,
    )
    pdf_bytes = output_path.read_bytes()

    assert b"BARCODE AREA" not in pdf_bytes


def test_render_cover_pdf_uses_exact_kdp_wrap_size() -> None:
    book_brief = load_sample_brief()
    metadata = generate_metadata(book_brief)
    output_path = build_output_path("journal-cover-size")

    render_cover_pdf(
        book_brief=book_brief,
        metadata=metadata,
        output_path=output_path,
        page_count=100,
    )
    reader = PdfReader(str(output_path))
    media_box = reader.pages[0].mediabox

    assert round(float(media_box.width), 1) == 1258.2
    assert round(float(media_box.height), 1) == 810.0


def test_render_cover_pdf_rejects_too_few_pages() -> None:
    book_brief = load_sample_brief()
    metadata = generate_metadata(book_brief)
    output_path = build_output_path("invalid-cover")

    try:
        render_cover_pdf(
            book_brief=book_brief,
            metadata=metadata,
            output_path=output_path,
            page_count=10,
        )
    except ValueError as exc:
        assert str(exc) == "Paperback cover generation requires at least 24 pages"
    else:
        raise AssertionError("render_cover_pdf should reject page counts below paperback minimum")


def test_render_cover_preview_creates_high_resolution_png() -> None:
    book_brief = load_sample_brief()
    metadata = generate_metadata(book_brief)
    output_path = build_preview_path("journal-cover-preview")

    result = render_cover_preview(
        book_brief=book_brief,
        metadata=metadata,
        output_path=output_path,
        page_count=100,
    )

    assert result == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0
    assert output_path.read_bytes().startswith(b"\x89PNG")

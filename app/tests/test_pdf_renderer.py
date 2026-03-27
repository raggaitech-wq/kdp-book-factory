import json
from pathlib import Path
from uuid import uuid4

from pypdf import PdfReader

from app.agents.blueprint_agent import generate_blueprint
from app.agents.content_agent import generate_pages
from app.core.schemas import BookBrief
from app.renderers.pdf_renderer import render_pdf


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def build_output_path(name: str) -> Path:
    output_dir = Path("data/exports/test_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{name}-{uuid4().hex}.pdf"


def test_render_pdf_creates_non_empty_pdf_file() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:3]

    output_path = build_output_path("sample-journal")
    result_path = render_pdf(pages, output_path)

    assert result_path == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0
    assert output_path.read_bytes().startswith(b"%PDF")


def test_render_pdf_raises_for_empty_page_list() -> None:
    output_path = build_output_path("empty")

    try:
        render_pdf([], output_path)
    except ValueError as exc:
        assert str(exc) == "pages must contain at least one approved page"
    else:
        raise AssertionError("render_pdf should reject an empty page list")


def test_render_pdf_writes_multiple_pages() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:2]

    output_path = build_output_path("two-pages")
    render_pdf(pages, output_path)
    pdf_bytes = output_path.read_bytes()

    assert pdf_bytes.count(b"/Type /Page") >= 2


def test_render_pdf_uses_letter_trim_size() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)[:1]

    output_path = build_output_path("trim-size")
    render_pdf(pages, output_path)

    reader = PdfReader(str(output_path))
    media_box = reader.pages[0].mediabox
    width = round(float(media_box.width), 3)
    height = round(float(media_box.height), 3)

    assert width == 612.0
    assert height == 792.0

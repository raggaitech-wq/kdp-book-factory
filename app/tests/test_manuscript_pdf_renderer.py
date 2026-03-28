from pathlib import Path
import sys
from uuid import uuid4

from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.renderers.manuscript_pdf_renderer import ManuscriptExportSpec, render_manuscript_pdf


def build_output_path(name: str) -> Path:
    output_dir = Path("data/exports/test_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{name}-{uuid4().hex}.pdf"


def test_render_manuscript_pdf_creates_non_empty_pdf_file() -> None:
    markdown = "\n".join(
        [
            "[TITLE_PAGE]",
            "# Sample Book",
            "## A Calm Subtitle",
            "**Author Name**",
            "[PAGEBREAK]",
            "# Chapter 1",
            "## Chapter 1",
            "# A Gentle Opening",
            "This is a short test paragraph for the manuscript renderer.",
            "",
            "### Micro-Step:",
            "- Do one small thing",
            "- Keep going gently",
        ]
    )

    output_path = build_output_path("sample-manuscript")
    result_path = render_manuscript_pdf(markdown, output_path)

    assert result_path == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0
    assert output_path.read_bytes().startswith(b"%PDF")


def test_render_manuscript_pdf_uses_six_by_nine_trim() -> None:
    markdown = "\n".join(
        [
            "# Chapter 1",
            "## Chapter 1",
            "# Test Title",
            "A paragraph.",
        ]
    )

    output_path = build_output_path("trim-size-manuscript")
    render_manuscript_pdf(markdown, output_path)

    reader = PdfReader(str(output_path))
    media_box = reader.pages[0].mediabox
    width = round(float(media_box.width), 3)
    height = round(float(media_box.height), 3)

    assert width == 432.0
    assert height == 648.0


def test_render_manuscript_pdf_supports_custom_planner_trim_with_bleed() -> None:
    markdown = "\n".join(
        [
            "[TITLE_PAGE]",
            "# Premium Planner",
            "## Weekly reset",
            "**Author Name**",
            "[PAGEBREAK]",
            "# Section",
            "## Daily Focus",
            "A short paragraph.",
        ]
    )

    output_path = build_output_path("custom-planner-trim")
    render_manuscript_pdf(
        markdown,
        output_path,
        export_spec=ManuscriptExportSpec(
            trim_width_inches=8.5,
            trim_height_inches=11.0,
            page_width_with_bleed_inches=8.625,
            page_height_with_bleed_inches=11.25,
            bleed_inches=0.125,
            top_margin_inches=0.75,
            bottom_margin_inches=0.75,
            inside_margin_inches=0.875,
            outside_margin_inches=0.5,
        ),
    )

    reader = PdfReader(str(output_path))
    media_box = reader.pages[0].mediabox
    width = round(float(media_box.width), 3)
    height = round(float(media_box.height), 3)

    assert width == 621.0
    assert height == 810.0

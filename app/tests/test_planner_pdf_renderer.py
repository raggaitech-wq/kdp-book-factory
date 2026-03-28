from pathlib import Path
import sys
from uuid import uuid4

from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.renderers.planner_pdf_renderer import render_planner_pdf


def build_output_path(name: str) -> Path:
    output_dir = Path("data/exports/test_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{name}-{uuid4().hex}.pdf"


def test_render_planner_pdf_creates_non_empty_pdf_file() -> None:
    markdown = "\n".join(
        [
            "[TITLE PAGE]",
            "# Sample Planner",
            "## Calm and clear",
            "[PAGE]",
            "# Daily Page",
            "## Gentle structure",
            "- [ ] one small task",
            "- [ ] one easy win",
        ]
    )
    output_path = build_output_path("sample-planner")
    result = render_planner_pdf(markdown, output_path)
    assert result == output_path
    assert output_path.exists()
    assert output_path.read_bytes().startswith(b"%PDF")


def test_render_planner_pdf_uses_landscape_spread_size() -> None:
    markdown = "\n".join(["[PAGE]", "# Test", "Body"])
    output_path = build_output_path("planner-size")
    render_planner_pdf(markdown, output_path)
    reader = PdfReader(str(output_path))
    media_box = reader.pages[0].mediabox
    width = round(float(media_box.width), 3)
    height = round(float(media_box.height), 3)
    assert width == 1242.0
    assert height == 810.0

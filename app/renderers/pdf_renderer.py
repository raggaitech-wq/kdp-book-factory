from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from app.core.schemas import PageSpec
from app.renderers.block_renderers import default_content_width, draw_block, draw_writing_lines
from app.renderers.layout_utils import get_content_bounds, get_page_dimensions


TITLE_COLOR = HexColor("#111111")
META_COLOR = HexColor("#666666")


def _draw_page_header(canvas: Canvas, page: PageSpec) -> float:
    bounds = get_content_bounds()
    current_y = bounds["top"]

    canvas.setFillColor(META_COLOR)
    canvas.setFont("Helvetica", 10)
    canvas.drawString(bounds["left"], current_y, page.section_title)
    current_y -= 20

    canvas.setFillColor(TITLE_COLOR)
    canvas.setFont("Helvetica-Bold", 16)
    title = page.section_title if page.page_number == 1 else f"Reflection Page {page.page_number}"
    canvas.drawString(bounds["left"], current_y, title)
    current_y -= 28

    return current_y


def _draw_page_number(canvas: Canvas, page_number: int) -> None:
    page_width, _ = get_page_dimensions()
    bounds = get_content_bounds()

    canvas.setFillColor(META_COLOR)
    canvas.setFont("Helvetica", 10)
    canvas.drawCentredString(page_width / 2, bounds["bottom"] - 18, str(page_number))


def render_page(canvas: Canvas, page: PageSpec) -> None:
    bounds = get_content_bounds()
    current_y = _draw_page_header(canvas, page)

    for block in page.blocks:
        current_y = draw_block(
            canvas=canvas,
            block=block,
            x=bounds["left"],
            y=current_y,
            width=default_content_width(),
        )

    draw_writing_lines(
        canvas=canvas,
        start_y=current_y,
        bottom_y=bounds["bottom"] + 18,
        left_x=bounds["left"],
        right_x=bounds["right"],
    )
    _draw_page_number(canvas, page.page_number)
    canvas.showPage()


def render_pdf(pages: list[PageSpec], output_path: str | Path) -> Path:
    if not pages:
        raise ValueError("pages must contain at least one approved page")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    canvas = Canvas(str(output_path), pagesize=get_page_dimensions())
    canvas.setTitle("KDP Book Interior")

    for page in pages:
        render_page(canvas, page)

    canvas.save()
    return output_path

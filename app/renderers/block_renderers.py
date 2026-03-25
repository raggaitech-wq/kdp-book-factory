from __future__ import annotations

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from app.core.schemas import ContentBlock
from app.renderers.layout_utils import CONTENT_WIDTH, LEFT_MARGIN, RIGHT_MARGIN, writing_line_positions


TEXT_COLOR = HexColor("#222222")
LINE_COLOR = HexColor("#B7B7B7")


def _wrap_text(text: str, font_name: str, font_size: int, max_width: float) -> list[str]:
    words = text.split()
    if not words:
        return [""]

    lines: list[str] = []
    current_line = words[0]

    for word in words[1:]:
        trial_line = f"{current_line} {word}"
        if stringWidth(trial_line, font_name, font_size) <= max_width:
            current_line = trial_line
        else:
            lines.append(current_line)
            current_line = word

    lines.append(current_line)
    return lines


def draw_block(canvas: Canvas, block: ContentBlock, x: float, y: float, width: float) -> float:
    canvas.setFillColor(TEXT_COLOR)
    canvas.setFont("Helvetica", 11)

    label = block.prompt_label.replace("_", " ").title() if block.prompt_label else "Prompt"
    canvas.drawString(x, y, label)
    y -= 16

    wrapped_lines = _wrap_text(block.text, "Helvetica", 11, width)
    for line in wrapped_lines:
        canvas.drawString(x, y, line)
        y -= 14

    y -= 8
    return y


def draw_writing_lines(
    canvas: Canvas,
    start_y: float,
    bottom_y: float,
    left_x: float = LEFT_MARGIN,
    right_x: float = 612 - RIGHT_MARGIN,
    spacing: float = 18,
) -> None:
    canvas.setStrokeColor(LINE_COLOR)
    canvas.setLineWidth(0.5)

    for line_y in writing_line_positions(start_y, bottom_y, spacing):
        canvas.line(left_x, line_y, right_x, line_y)


def default_content_width() -> float:
    return CONTENT_WIDTH

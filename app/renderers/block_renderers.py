from __future__ import annotations

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from app.core.schemas import ContentBlock
from app.renderers.layout_utils import writing_line_positions


TEXT_COLOR = HexColor("#1C1A17")
MUTED_TEXT = HexColor("#6D655B")
SOFT_TEXT = HexColor("#8A8175")
LINE_COLOR = HexColor("#CFC7BB")
ACCENT_COLOR = HexColor("#A2927D")
PANEL_FILL = HexColor("#F7F2EA")
PANEL_ALT_FILL = HexColor("#FCFAF6")


def _theme_value(theme: dict[str, HexColor] | None, key: str, default: HexColor) -> HexColor:
    if theme and key in theme:
        return theme[key]
    return default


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


def _format_label(block: ContentBlock) -> str:
    if not block.prompt_label:
        return "Prompt"
    return block.prompt_label.replace("_", " ").title()


def estimate_block_height(block: ContentBlock, width: float, style: str = "default") -> float:
    prompt_label = block.prompt_label or ""

    if prompt_label == "title":
        if style == "centered_title":
            title_lines = _wrap_text(block.text, "KDPTitle", 16, width)
            return 42 + (len(title_lines) * 20) + 14
        title_lines = _wrap_text(block.text, "KDPTitle", 14, width)
        return 30 + (len(title_lines) * 18) + 12

    if prompt_label in {"free_write", "writing_lines", "notes_section"}:
        wrapped_intro = _wrap_text(block.text, "KDPBody", 10, width)
        return 26 + (len(wrapped_intro) * 13) + 140

    if prompt_label == "sketch_box":
        wrapped_intro = _wrap_text(block.text, "KDPBody", 10, width - 20)
        return 28 + (len(wrapped_intro) * 13) + 186

    if prompt_label == "checkbox_group":
        return 92

    wrapped_lines = _wrap_text(block.text, "KDPBody", 11, width - 20)
    return 34 + (len(wrapped_lines) * 16) + 18


def draw_title_block(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    theme: dict[str, HexColor] | None = None,
) -> float:
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    canvas.setStrokeColor(accent)
    canvas.setLineWidth(0.8)
    canvas.line(x, y - 10, x + 48, y - 10)

    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.setFont("KDPSans", 8.5)
    canvas.drawString(x, y + 2, "JOURNAL FOCUS")

    canvas.setFillColor(TEXT_COLOR)
    canvas.setFont("KDPTitle", 14)
    for line in _wrap_text(block.text, "KDPTitle", 14, width):
        canvas.drawString(x, y - 18, line)
        y -= 18

    return y - 10


def draw_centered_title_block(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    theme: dict[str, HexColor] | None = None,
) -> float:
    title_lines = _wrap_text(block.text, "KDPTitle", 16, width)
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    canvas.setStrokeColor(accent)
    canvas.setLineWidth(1)
    canvas.line(x + (width * 0.3), y - 8, x + (width * 0.7), y - 8)

    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.setFont("KDPSans", 8.5)
    canvas.drawCentredString(x + (width / 2), y + 4, "GUIDED JOURNAL")
    y -= 24

    canvas.setFillColor(TEXT_COLOR)
    canvas.setFont("KDPTitle", 16)
    for line in title_lines:
        canvas.drawCentredString(x + (width / 2), y, line)
        y -= 20

    return y - 6


def draw_prompt_panel(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    fill_color: HexColor,
    theme: dict[str, HexColor] | None = None,
) -> float:
    label = _format_label(block)
    wrapped_lines = _wrap_text(block.text, "KDPBody", 11, width - 20)
    block_height = estimate_block_height(block, width)
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    panel_stroke = _theme_value(theme, "panel_stroke", HexColor("#DED5C9"))
    badge_fill = _theme_value(theme, "badge", HexColor("#EEE5D8"))

    canvas.setFillColor(fill_color)
    canvas.setStrokeColor(panel_stroke)
    canvas.setLineWidth(0.6)
    canvas.roundRect(x, y - block_height + 8, width, block_height, 10, stroke=1, fill=1)

    canvas.setFillColor(badge_fill)
    canvas.setStrokeColor(badge_fill)
    canvas.roundRect(x + 12, y - 16, 86, 14, 7, stroke=0, fill=1)

    canvas.setFillColor(MUTED_TEXT)
    canvas.setFont("KDPSansBold", 8)
    canvas.drawString(x + 18, y - 7, label.upper())

    canvas.setStrokeColor(accent)
    canvas.setLineWidth(1.2)
    canvas.line(x + 12, y - 24, x + width - 12, y - 24)

    y -= 36
    canvas.setFillColor(TEXT_COLOR)
    canvas.setFont("KDPBody", 11)
    for line in wrapped_lines:
        canvas.drawString(x + 12, y, line)
        y -= 16

    return y - 18


def draw_writing_area(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    bottom_y: float,
    theme: dict[str, HexColor] | None = None,
) -> float:
    label = _format_label(block)
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    soft = _theme_value(theme, "soft", PANEL_ALT_FILL)
    panel_stroke = _theme_value(theme, "panel_stroke", LINE_COLOR)
    intro_lines = _wrap_text(block.text, "KDPBody", 10, width - 24)
    writing_top = y - 42 - (len(intro_lines) * 13)

    canvas.setFillColor(soft)
    canvas.setStrokeColor(panel_stroke)
    canvas.setLineWidth(0.6)
    canvas.roundRect(x, bottom_y, width, max(92, writing_top - bottom_y + 16), 12, stroke=1, fill=1)

    canvas.setFillColor(_theme_value(theme, "badge", HexColor("#EEE5D8")))
    canvas.roundRect(x + 12, y - 10, 98, 14, 7, stroke=0, fill=1)
    canvas.setFillColor(MUTED_TEXT)
    canvas.setFont("KDPSansBold", 8)
    canvas.drawString(x + 18, y - 1, label.upper())
    y -= 14

    wrapped_intro = _wrap_text(block.text, "KDPBody", 10, width - 24)
    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.setFont("KDPBody", 10)
    for line in wrapped_intro:
        canvas.drawString(x + 12, y, line)
        y -= 13

    canvas.setStrokeColor(accent)
    canvas.setLineWidth(1)
    canvas.line(x + 12, y - 2, x + width - 12, y - 2)
    y -= 14
    draw_writing_lines(
        canvas=canvas,
        start_y=y,
        bottom_y=bottom_y,
        left_x=x + 12,
        right_x=x + width - 12,
        spacing=20,
    )
    return bottom_y - 8


def draw_checkbox_area(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    theme: dict[str, HexColor] | None = None,
) -> float:
    soft = _theme_value(theme, "soft", PANEL_ALT_FILL)
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    panel_stroke = _theme_value(theme, "panel_stroke", LINE_COLOR)
    canvas.setFillColor(soft)
    canvas.setStrokeColor(panel_stroke)
    canvas.roundRect(x, y - 92, width, 96, 12, stroke=1, fill=1)

    canvas.setFillColor(MUTED_TEXT)
    canvas.setFont("KDPSansBold", 8)
    canvas.drawString(x + 12, y - 4, _format_label(block).upper())
    y -= 16

    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.setFont("KDPBody", 10)
    canvas.drawString(x + 12, y, block.text)
    y -= 14

    canvas.setStrokeColor(accent)
    canvas.setLineWidth(0.8)
    column_width = (width - 24) / 2
    for row in range(3):
        for col in range(2):
            box_x = x + 12 + (col * column_width)
            box_y = y - (row * 22)
            canvas.rect(box_x, box_y - 8, 8, 8, stroke=1, fill=0)
            canvas.line(box_x + 14, box_y - 4, box_x + column_width - 8, box_y - 4)

    return y - 74


def draw_sketch_area(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    bottom_y: float,
    theme: dict[str, HexColor] | None = None,
) -> float:
    soft = _theme_value(theme, "soft", PANEL_ALT_FILL)
    accent = _theme_value(theme, "accent", ACCENT_COLOR)
    panel_stroke = _theme_value(theme, "panel_stroke", LINE_COLOR)
    intro_lines = _wrap_text(block.text, "KDPBody", 10, width - 24)
    sketch_top = y - 40 - (len(intro_lines) * 13)
    panel_height = max(160, sketch_top - bottom_y + 16)

    canvas.setFillColor(soft)
    canvas.setStrokeColor(panel_stroke)
    canvas.setLineWidth(0.6)
    canvas.roundRect(x, bottom_y, width, panel_height, 12, stroke=1, fill=1)

    canvas.setFillColor(_theme_value(theme, "badge", HexColor("#EEE5D8")))
    canvas.roundRect(x + 12, y - 10, 92, 14, 7, stroke=0, fill=1)
    canvas.setFillColor(MUTED_TEXT)
    canvas.setFont("KDPSansBold", 8)
    canvas.drawString(x + 18, y - 1, "SKETCH BOX")
    y -= 14

    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.setFont("KDPBody", 10)
    for line in intro_lines:
        canvas.drawString(x + 12, y, line)
        y -= 13

    box_top = y - 6
    box_bottom = bottom_y + 16
    canvas.setStrokeColor(accent)
    canvas.setLineWidth(1)
    canvas.roundRect(x + 12, box_bottom, width - 24, max(116, box_top - box_bottom), 10, stroke=1, fill=0)

    canvas.setStrokeColor(panel_stroke)
    canvas.setLineWidth(0.5)
    grid_left = x + 20
    grid_right = x + width - 20
    grid_width = grid_right - grid_left
    grid_top = box_top - 8
    grid_bottom = box_bottom + 8
    for fraction in [0.25, 0.5, 0.75]:
        canvas.line(grid_left + (grid_width * fraction), grid_bottom, grid_left + (grid_width * fraction), grid_top)
    current_y = grid_bottom + 24
    while current_y < grid_top:
        canvas.line(grid_left, current_y, grid_right, current_y)
        current_y += 24

    canvas.setFont("KDPSans", 7.5)
    canvas.setFillColor(_theme_value(theme, "meta", SOFT_TEXT))
    canvas.drawString(x + 20, box_bottom - 10, "Use this box to map zones, traffic flow, or calmer storage ideas.")
    return bottom_y - 8


def draw_block(
    canvas: Canvas,
    block: ContentBlock,
    x: float,
    y: float,
    width: float,
    bottom_y: float,
    block_index: int,
    style: str = "default",
    theme: dict[str, HexColor] | None = None,
) -> float:
    prompt_label = block.prompt_label or ""

    if prompt_label == "title":
        if style == "centered_title":
            return draw_centered_title_block(canvas, block, x, y, width, theme=theme)
        return draw_title_block(canvas, block, x, y, width, theme=theme)

    if prompt_label in {"free_write", "writing_lines", "notes_section"}:
        return draw_writing_area(canvas, block, x, y, width, bottom_y, theme=theme)

    if prompt_label == "sketch_box":
        return draw_sketch_area(canvas, block, x, y, width, bottom_y, theme=theme)

    if prompt_label == "checkbox_group":
        return draw_checkbox_area(canvas, block, x, y, width, theme=theme)

    default_fill = PANEL_FILL if block_index % 2 == 0 else PANEL_ALT_FILL
    fill_color = _theme_value(theme, "panel_fill", default_fill)
    alt_fill = _theme_value(theme, "panel_alt_fill", PANEL_ALT_FILL)
    if block_index % 2 != 0:
        fill_color = alt_fill
    return draw_prompt_panel(canvas, block, x, y, width, fill_color, theme=theme)


def draw_writing_lines(
    canvas: Canvas,
    start_y: float,
    bottom_y: float,
    left_x: float,
    right_x: float,
    spacing: float = 19,
) -> None:
    canvas.setStrokeColor(LINE_COLOR)
    canvas.setLineWidth(0.75)

    for index, line_y in enumerate(writing_line_positions(start_y, bottom_y, spacing)):
        inset = 0 if index % 2 == 0 else 4
        canvas.line(left_x + inset, line_y, right_x - inset, line_y)


def draw_section_badge(
    canvas: Canvas,
    x: float,
    y: float,
    text: str,
    theme: dict[str, HexColor] | None = None,
) -> None:
    badge_width = min(240, max(110, stringWidth(text, "KDPSansBold", 8) + 28))
    canvas.setFillColor(_theme_value(theme, "ribbon", HexColor("#2F4A73")))
    canvas.setStrokeColor(_theme_value(theme, "ribbon", HexColor("#2F4A73")))
    canvas.roundRect(x, y - 12, badge_width, 18, 9, stroke=1, fill=1)
    canvas.setFillColor(_theme_value(theme, "ribbon_text", HexColor("#FFFDF8")))
    canvas.setFont("KDPSansBold", 8)
    canvas.drawString(x + 12, y - 1, text.upper())

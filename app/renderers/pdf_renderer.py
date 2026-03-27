from __future__ import annotations

from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from app.core.schemas import ContentBlock, PageSpec
from app.renderers.block_renderers import draw_block, draw_section_badge, estimate_block_height
from app.renderers.layout_utils import (
    KDP_MIN_FONT_SIZE,
    get_content_bounds,
    get_page_dimensions,
    register_brand_fonts,
)


TITLE_COLOR = HexColor("#191714")
META_COLOR = HexColor("#71695D")
ACCENT_COLOR = HexColor("#A2927D")
DIVIDER_COLOR = HexColor("#D8CFBF")
BACKGROUND_TINT = HexColor("#FBF8F2")
SECTION_TINT = HexColor("#F3ECE1")
PAPER_TINT = HexColor("#FEFCF8")

INTRO_TEMPLATES = {"intro_text", "how_to_use", "intention_setting"}
DAILY_TEMPLATES = {"daily_prompt_page_v1", "daily_prompt_page_v2"}
GRATITUDE_TEMPLATES = {"gratitude_list_page", "gratitude_reflection_page"}
GOAL_TEMPLATES = {"goal_setting_page", "goal_breakdown_page"}
EMOTION_TEMPLATES = {"emotion_checkin_page", "trigger_reflection_page"}
WEEKLY_TEMPLATES = {"weekly_review_page", "weekly_planning_page"}
DECLUTTER_INTRO_TEMPLATES = {"declutter_intro_page"}
DECLUTTER_AUDIT_TEMPLATES = {"clutter_hotspot_audit_page", "digital_declutter_page", "decision_edit_page"}
DECLUTTER_RESET_TEMPLATES = {"room_reset_plan_page"}
DECLUTTER_SKETCH_TEMPLATES = {"declutter_sketch_page"}
DECLUTTER_MAINTENANCE_TEMPLATES = {"maintenance_reset_page"}
SECTION_REFLECTIONS = {
    "Introduction and Journal Guide": "A calm beginning for the pages ahead.",
    "Daily Self-Reflection": "Return to yourself with honesty, softness, and attention.",
    "Gratitude Practice": "Notice what remains good, steady, and quietly meaningful.",
    "Goal Clarity and Intention Setting": "Let direction come from truth, not pressure.",
    "Emotional Awareness Check-Ins": "Name what is present, and let that be enough for now.",
    "Weekly Reflection and Reset": "Close the week with care and begin again with clarity.",
}
SECTION_QUOTES = {
    "Introduction and Journal Guide": "Begin where you are. Let the page meet you there.",
    "Daily Self-Reflection": "Stillness is not empty. It is where clarity can finally speak.",
    "Gratitude Practice": "There is a quieter life inside the things we pause long enough to notice.",
    "Goal Clarity and Intention Setting": "Direction becomes gentler when it is rooted in what matters.",
    "Emotional Awareness Check-Ins": "Naming a feeling does not make it heavier. It makes it visible.",
    "Weekly Reflection and Reset": "You are allowed to begin again, softly and with intention.",
}
SECTION_MONOGRAMS = {
    "Introduction and Journal Guide": "I",
    "Daily Self-Reflection": "R",
    "Gratitude Practice": "G",
    "Goal Clarity and Intention Setting": "V",
    "Emotional Awareness Check-Ins": "E",
    "Weekly Reflection and Reset": "W",
}
SECTION_THEMES = {
    "Introduction and Journal Guide": {
        "accent": HexColor("#55504A"),
        "soft": HexColor("#F0ECE6"),
        "badge": HexColor("#E4DDD2"),
        "ribbon": HexColor("#3D3A36"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FAF7F2"),
        "panel_alt_fill": HexColor("#F3EEE7"),
        "panel_stroke": HexColor("#D7CFC4"),
        "meta": HexColor("#6D675F"),
    },
    "Daily Self-Reflection": {
        "accent": HexColor("#6D655B"),
        "soft": HexColor("#F3ECE2"),
        "badge": HexColor("#EAE1D4"),
        "ribbon": HexColor("#4B453E"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FBF7F1"),
        "panel_alt_fill": HexColor("#F6EEE2"),
        "panel_stroke": HexColor("#DDD0C1"),
        "meta": HexColor("#7E7265"),
    },
    "Gratitude Practice": {
        "accent": HexColor("#6E675D"),
        "soft": HexColor("#F1ECE5"),
        "badge": HexColor("#E5DED3"),
        "ribbon": HexColor("#504A43"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FBF8F4"),
        "panel_alt_fill": HexColor("#F4EFE8"),
        "panel_stroke": HexColor("#D7D0C6"),
        "meta": HexColor("#756D64"),
    },
    "Goal Clarity and Intention Setting": {
        "accent": HexColor("#71685E"),
        "soft": HexColor("#F3ECE4"),
        "badge": HexColor("#E8DDD1"),
        "ribbon": HexColor("#4E4741"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FBF7F3"),
        "panel_alt_fill": HexColor("#F4EDE6"),
        "panel_stroke": HexColor("#DDD2C7"),
        "meta": HexColor("#776E66"),
    },
    "Emotional Awareness Check-Ins": {
        "accent": HexColor("#6B645C"),
        "soft": HexColor("#F2EEE8"),
        "badge": HexColor("#E5DED4"),
        "ribbon": HexColor("#49443E"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FBF8F4"),
        "panel_alt_fill": HexColor("#F3EEE7"),
        "panel_stroke": HexColor("#D8D0C7"),
        "meta": HexColor("#756D64"),
    },
    "Weekly Reflection and Reset": {
        "accent": HexColor("#6F685F"),
        "soft": HexColor("#F1ECE5"),
        "badge": HexColor("#E5DDD3"),
        "ribbon": HexColor("#4E4842"),
        "ribbon_text": HexColor("#FFFDF8"),
        "panel_fill": HexColor("#FBF8F4"),
        "panel_alt_fill": HexColor("#F3EEE7"),
        "panel_stroke": HexColor("#D8D0C7"),
        "meta": HexColor("#766E65"),
    },
}


def _wrap_text(text: str, font_name: str, font_size: float, max_width: float) -> list[str]:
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


def _fit_wrapped_text(
    text: str,
    font_name: str,
    max_font_size: float,
    min_font_size: float,
    max_width: float,
    max_lines: int,
) -> tuple[float, list[str]]:
    font_size = max_font_size
    while font_size >= min_font_size:
        lines = _wrap_text(text, font_name, font_size, max_width)
        if len(lines) <= max_lines:
            return font_size, lines
        font_size -= 0.5

    lines = _wrap_text(text, font_name, min_font_size, max_width)
    if len(lines) > max_lines:
        trimmed = lines[:max_lines]
        last_line_words = trimmed[-1].split()
        if last_line_words:
            trimmed[-1] = " ".join(last_line_words[:-1] or last_line_words) + "..."
        lines = trimmed
    return min_font_size, lines


def _is_section_opener(previous_page: PageSpec | None, page: PageSpec) -> bool:
    return previous_page is None or previous_page.section_title != page.section_title


def _extract_page_title(page: PageSpec) -> str:
    if page.blocks and page.blocks[0].prompt_label == "title":
        return page.blocks[0].text
    return "Pause. Notice. Write with honesty."


def _body_blocks(page: PageSpec) -> list[ContentBlock]:
    if page.blocks and page.blocks[0].prompt_label == "title":
        return page.blocks[1:]
    return page.blocks


def _section_theme(page: PageSpec) -> dict[str, HexColor]:
    return SECTION_THEMES.get(
        page.section_title,
        {
            "accent": ACCENT_COLOR,
            "soft": SECTION_TINT,
            "badge": HexColor("#EEE5D8"),
            "ribbon": HexColor("#4A5C73"),
            "ribbon_text": HexColor("#FFFDF8"),
            "panel_fill": BACKGROUND_TINT,
            "panel_alt_fill": PAPER_TINT,
            "panel_stroke": HexColor("#DDD3C6"),
            "meta": META_COLOR,
        },
    )


def _draw_page_frame(canvas: Canvas, page_number: int, section_opener: bool) -> None:
    bounds = get_content_bounds(page_number)
    page_width, page_height = get_page_dimensions()

    canvas.setFillColor(PAPER_TINT)
    canvas.rect(0, 0, page_width, page_height, stroke=0, fill=1)

    if section_opener:
        canvas.setFillColor(BACKGROUND_TINT)
        canvas.rect(0, page_height - 184, page_width, 184, stroke=0, fill=1)

    canvas.setStrokeColor(DIVIDER_COLOR)
    canvas.setLineWidth(0.8)
    canvas.line(bounds["left"], bounds["header_bottom"], bounds["right"], bounds["header_bottom"])

    if section_opener:
        canvas.setStrokeColor(ACCENT_COLOR)
        canvas.setLineWidth(2)
        canvas.line(bounds["left"], bounds["header_bottom"] + 16, bounds["left"] + 94, bounds["header_bottom"] + 16)
        canvas.line(bounds["right"] - 44, bounds["top"] + 2, bounds["right"], bounds["top"] + 2)


def _draw_ornaments(canvas: Canvas, page: PageSpec, section_opener: bool) -> None:
    bounds = get_content_bounds(page.page_number)
    theme = _section_theme(page)
    page_width, page_height = get_page_dimensions()
    canvas.setFillColor(theme["soft"])
    canvas.setStrokeColor(theme["soft"])
    canvas.circle(bounds["right"] - 12, bounds["top"] + 12, 30 if section_opener else 18, stroke=0, fill=1)
    canvas.circle(bounds["left"] + 18, bounds["bottom"] + 12, 18, stroke=0, fill=1)
    canvas.circle(bounds["right"] - 54, bounds["bottom"] + 20, 10, stroke=0, fill=1)
    canvas.roundRect(page_width - 128, page_height - 110, 112, 84, 24, stroke=0, fill=1)

    if section_opener:
        canvas.setFillColor(theme["badge"])
        canvas.roundRect(bounds["left"], bounds["top"] - 34, bounds["width"] * 0.72, 34, 17, stroke=0, fill=1)
        canvas.circle(bounds["right"] - 96, bounds["header_bottom"] + 34, 48, stroke=0, fill=1)
        canvas.circle(bounds["right"] - 52, bounds["header_bottom"] + 22, 18, stroke=0, fill=1)

    canvas.setStrokeColor(theme["accent"])
    canvas.setLineWidth(0.9)
    canvas.line(bounds["right"] - 74, bounds["top"] + 4, bounds["right"] - 20, bounds["top"] + 4)
    canvas.line(bounds["right"] - 52, bounds["top"] - 6, bounds["right"] - 12, bounds["top"] - 6)
    canvas.line(bounds["left"], bounds["bottom"] + 18, bounds["left"] + 40, bounds["bottom"] + 18)
    canvas.line(bounds["left"], bounds["bottom"] + 10, bounds["left"] + 28, bounds["bottom"] + 10)


def _draw_section_quote_panel(canvas: Canvas, page: PageSpec, title_y: float) -> float:
    bounds = get_content_bounds(page.page_number)
    theme = _section_theme(page)
    quote = SECTION_QUOTES.get(page.section_title, "Write with honesty. Return with gentleness.")
    panel_width = min(bounds["width"] * 0.64, 360)
    panel_height = 64
    panel_x = bounds["center_x"] - (panel_width / 2)
    panel_y = title_y - 74

    canvas.setFillColor(theme["panel_fill"])
    canvas.setStrokeColor(theme["panel_stroke"])
    canvas.setLineWidth(0.8)
    canvas.roundRect(panel_x, panel_y, panel_width, panel_height, 18, stroke=1, fill=1)

    canvas.setStrokeColor(theme["accent"])
    canvas.setLineWidth(2)
    canvas.line(panel_x + 18, panel_y + panel_height - 14, panel_x + 84, panel_y + panel_height - 14)

    canvas.setFillColor(theme["meta"])
    canvas.setFont("KDPSansBold", 7.8)
    canvas.drawString(panel_x + 18, panel_y + panel_height - 11, "SECTION REFLECTION")

    canvas.setFillColor(TITLE_COLOR)
    canvas.setFont("KDPBody", 10)
    canvas.drawCentredString(bounds["center_x"], panel_y + 24, quote)
    return panel_y - 16


def _draw_section_monogram(canvas: Canvas, page: PageSpec) -> None:
    bounds = get_content_bounds(page.page_number)
    theme = _section_theme(page)
    monogram = SECTION_MONOGRAMS.get(page.section_title, page.section_title[:1].upper())

    canvas.setFillColor(theme["badge"])
    canvas.setStrokeColor(theme["badge"])
    canvas.circle(bounds["right"] - 90, bounds["header_bottom"] + 38, 54, stroke=0, fill=1)
    canvas.setFillColor(theme["accent"])
    canvas.setFont("KDPTitleBold", 48)
    canvas.drawCentredString(bounds["right"] - 90, bounds["header_bottom"] + 20, monogram)


def _draw_page_header(canvas: Canvas, page: PageSpec, section_opener: bool, page_title: str) -> float:
    bounds = get_content_bounds(page.page_number)
    theme = _section_theme(page)
    if section_opener:
        ribbon_width = min(bounds["width"] * 0.8, 420)
        ribbon_x = bounds["center_x"] - (ribbon_width / 2)
        ribbon_y = bounds["top"] - 24
        canvas.setFillColor(theme["ribbon"])
        canvas.roundRect(ribbon_x, ribbon_y, ribbon_width, 28, 14, stroke=0, fill=1)
        canvas.setFillColor(theme["ribbon_text"])
        canvas.setFont("KDPSansBold", 9)
        canvas.drawCentredString(bounds["center_x"], ribbon_y + 10, page.section_title.upper())

        current_y = ribbon_y - 24
        canvas.setFillColor(theme["meta"])
        canvas.setFont("KDPSans", 8.5)
        canvas.drawCentredString(bounds["center_x"], current_y, f"GUIDED REFLECTION PAGE {page.page_number:03d}")
        current_y -= 24

        _draw_section_monogram(canvas, page)

        title_font_size, wrapped_title = _fit_wrapped_text(
            page_title,
            "KDPTitleBold",
            22,
            max(KDP_MIN_FONT_SIZE + 3, 10),
            bounds["width"] - 84,
            2,
        )
        canvas.setFillColor(TITLE_COLOR)
        canvas.setFont("KDPTitleBold", title_font_size)
        title_leading = max(title_font_size + 4, 16)
        for line in wrapped_title:
            canvas.drawCentredString(bounds["center_x"], current_y, line)
            current_y -= title_leading

        canvas.setFillColor(theme["meta"])
        canvas.setFont("KDPBody", 10.5)
        for line in _wrap_text(
            SECTION_REFLECTIONS.get(page.section_title, "A calm place to continue inward."),
            "KDPBody",
            10.5,
            bounds["width"] - 100,
        ):
            canvas.drawCentredString(bounds["center_x"], current_y, line)
            current_y -= 13
        current_y -= 2

        current_y = _draw_section_quote_panel(canvas, page, current_y)

        canvas.setStrokeColor(theme["accent"])
        canvas.setLineWidth(1.2)
        canvas.line(bounds["center_x"] - 46, current_y, bounds["center_x"] + 46, current_y)
        return current_y - 18

    current_y = bounds["top"] - 8
    draw_section_badge(canvas, bounds["left"], current_y, page.section_title, theme=theme)
    current_y -= 30

    canvas.setFillColor(theme["meta"])
    canvas.setFont("KDPSans", 8.5)
    canvas.drawString(bounds["left"], current_y, f"GUIDED REFLECTION PAGE {page.page_number:03d}")
    current_y -= 20

    title_font_size, wrapped_title = _fit_wrapped_text(
        page_title,
        "KDPTitle",
        18,
        max(KDP_MIN_FONT_SIZE + 2, 9),
        bounds["width"] - 12,
        2,
    )
    canvas.setFillColor(TITLE_COLOR)
    canvas.setFont("KDPTitle", title_font_size)
    title_leading = max(title_font_size + 3, 14)
    for line in wrapped_title:
        canvas.drawString(bounds["left"], current_y, line)
        current_y -= title_leading

    canvas.setFillColor(theme["meta"])
    canvas.setFont("KDPBody", 10.2)
    for line in _wrap_text(
        "Pause here. Let this page hold one honest layer of reflection.",
        "KDPBody",
        10.2,
        bounds["width"] - 20,
    ):
        canvas.drawString(bounds["left"], current_y, line)
        current_y -= 13
    current_y -= 3

    canvas.setStrokeColor(theme["accent"])
    canvas.setLineWidth(1.2)
    canvas.line(bounds["left"], current_y, bounds["left"] + 96, current_y)
    return current_y - 14


def _draw_footer(canvas: Canvas, page_number: int) -> None:
    page_width, _ = get_page_dimensions()
    bounds = get_content_bounds(page_number)

    capsule_width = 46
    capsule_x = (page_width / 2) - (capsule_width / 2)
    capsule_y = bounds["bottom"] + 8

    canvas.setFillColor(HexColor("#EEE5D8"))
    canvas.setStrokeColor(HexColor("#D6C8B6"))
    canvas.roundRect(capsule_x, capsule_y, capsule_width, 16, 8, stroke=1, fill=1)
    canvas.setFillColor(META_COLOR)
    canvas.setFont("KDPSansBold", 8)
    canvas.drawCentredString(page_width / 2, capsule_y + 5, str(page_number))


def _draw_two_column_pair(
    canvas: Canvas,
    left_block: ContentBlock,
    right_block: ContentBlock,
    x: float,
    y: float,
    width: float,
    bottom_y: float,
    block_index: int,
    theme: dict[str, HexColor],
) -> float:
    gutter = 14
    column_width = (width - gutter) / 2
    left_style = "default"
    right_style = "default"
    draw_block(canvas, left_block, x, y, column_width, bottom_y, block_index, style=left_style, theme=theme)
    draw_block(
        canvas,
        right_block,
        x + column_width + gutter,
        y,
        column_width,
        bottom_y,
        block_index + 1,
        style=right_style,
        theme=theme,
    )
    row_height = max(
        estimate_block_height(left_block, column_width, left_style),
        estimate_block_height(right_block, column_width, right_style),
    )
    return y - row_height - 10


def _draw_intro_layout(canvas: Canvas, page: PageSpec, start_y: float, bottom_y: float, width: float, x: float) -> None:
    current_y = start_y
    card_width = width * 0.8
    card_x = x + ((width - card_width) / 2)
    theme = _section_theme(page)

    for index, block in enumerate(_body_blocks(page), start=0):
        current_y = draw_block(canvas, block, card_x, current_y, card_width, bottom_y, index, theme=theme) - 12


def _draw_daily_layout(canvas: Canvas, page: PageSpec, start_y: float, bottom_y: float, width: float, x: float) -> None:
    prompt_1, prompt_2, prompt_3, free_write = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    if page.template_id == "daily_prompt_page_v1":
        current_y = _draw_two_column_pair(canvas, prompt_1, prompt_2, x, current_y, width, bottom_y, 0, theme)
        current_y = draw_block(canvas, prompt_3, x, current_y, width, bottom_y, 2, theme=theme) - 8
        draw_block(canvas, free_write, x, current_y, width, bottom_y, 3, theme=theme)
        return

    current_y = draw_block(canvas, prompt_1, x, current_y, width, bottom_y, 0, theme=theme) - 10
    current_y = _draw_two_column_pair(canvas, prompt_2, prompt_3, x, current_y, width, bottom_y, 1, theme)
    draw_block(canvas, free_write, x, current_y, width, bottom_y, 3, theme=theme)


def _draw_gratitude_layout(canvas: Canvas, page: PageSpec, start_y: float, bottom_y: float, width: float, x: float) -> None:
    prompt_a, prompt_b, free_write = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    if page.template_id == "gratitude_list_page":
        current_y = draw_block(canvas, prompt_a, x, current_y, width, bottom_y, 0, theme=theme) - 10
        current_y = draw_block(canvas, prompt_b, x, current_y, width, bottom_y, 1, theme=theme) - 8
        draw_block(canvas, free_write, x, current_y, width, bottom_y, 2, theme=theme)
        return

    current_y = _draw_two_column_pair(canvas, prompt_a, prompt_b, x, current_y, width, bottom_y, 0, theme)
    draw_block(canvas, free_write, x, current_y, width, bottom_y, 2, theme=theme)


def _draw_goal_emotion_weekly_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    block_a, block_b, block_c = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    if page.template_id in {"goal_breakdown_page", "trigger_reflection_page", "weekly_planning_page"}:
        current_y = draw_block(canvas, block_a, x, current_y, width, bottom_y, 0, theme=theme) - 10
        current_y = _draw_two_column_pair(canvas, block_b, block_c, x, current_y, width, bottom_y, 1, theme)
        return

    current_y = _draw_two_column_pair(canvas, block_a, block_b, x, current_y, width, bottom_y, 0, theme)
    draw_block(canvas, block_c, x, current_y, width, bottom_y, 2, theme=theme)


def _draw_declutter_intro_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    blocks = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    current_y = draw_block(canvas, blocks[0], x, current_y, width, bottom_y, 0, theme=theme) - 10
    _draw_two_column_pair(canvas, blocks[1], blocks[2], x, current_y, width, bottom_y, 1, theme)


def _draw_declutter_audit_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    blocks = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    current_y = _draw_two_column_pair(canvas, blocks[0], blocks[1], x, current_y, width, bottom_y, 0, theme)
    current_y = draw_block(canvas, blocks[2], x, current_y, width, bottom_y, 2, theme=theme) - 8
    draw_block(canvas, blocks[3], x, current_y, width, bottom_y, 3, theme=theme)


def _draw_declutter_reset_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    blocks = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    current_y = draw_block(canvas, blocks[0], x, current_y, width, bottom_y, 0, theme=theme) - 10
    current_y = _draw_two_column_pair(canvas, blocks[1], blocks[2], x, current_y, width, bottom_y, 1, theme)
    draw_block(canvas, blocks[3], x, current_y, width, bottom_y, 3, theme=theme)


def _draw_declutter_sketch_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    prompt_a, prompt_b, sketch_box = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    current_y = _draw_two_column_pair(canvas, prompt_a, prompt_b, x, current_y, width, bottom_y, 0, theme)
    draw_block(canvas, sketch_box, x, current_y, width, bottom_y, 2, theme=theme)


def _draw_declutter_maintenance_layout(
    canvas: Canvas,
    page: PageSpec,
    start_y: float,
    bottom_y: float,
    width: float,
    x: float,
) -> None:
    prompt_a, prompt_b, checkbox_group, notes_section = _body_blocks(page)
    current_y = start_y
    theme = _section_theme(page)
    current_y = _draw_two_column_pair(canvas, prompt_a, prompt_b, x, current_y, width, bottom_y, 0, theme)
    current_y = draw_block(canvas, checkbox_group, x, current_y, width, bottom_y, 2, theme=theme) - 8
    draw_block(canvas, notes_section, x, current_y, width, bottom_y, 3, theme=theme)


def _draw_page_body(canvas: Canvas, page: PageSpec, current_y: float) -> None:
    bounds = get_content_bounds(page.page_number)
    block_bottom_y = bounds["footer_top"] + 8

    if page.template_id in INTRO_TEMPLATES:
        _draw_intro_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DECLUTTER_INTRO_TEMPLATES:
        _draw_declutter_intro_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DAILY_TEMPLATES:
        _draw_daily_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DECLUTTER_AUDIT_TEMPLATES:
        _draw_declutter_audit_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DECLUTTER_RESET_TEMPLATES:
        _draw_declutter_reset_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DECLUTTER_SKETCH_TEMPLATES:
        _draw_declutter_sketch_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in DECLUTTER_MAINTENANCE_TEMPLATES:
        _draw_declutter_maintenance_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in GRATITUDE_TEMPLATES:
        _draw_gratitude_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return
    if page.template_id in GOAL_TEMPLATES | EMOTION_TEMPLATES | WEEKLY_TEMPLATES:
        _draw_goal_emotion_weekly_layout(canvas, page, current_y, block_bottom_y, bounds["width"], bounds["left"])
        return

    fallback_y = current_y
    theme = _section_theme(page)
    for index, block in enumerate(page.blocks):
        fallback_y = draw_block(
            canvas=canvas,
            block=block,
            x=bounds["left"],
            y=fallback_y,
            width=bounds["width"],
            bottom_y=block_bottom_y,
            block_index=index,
            theme=theme,
        )


def render_page(canvas: Canvas, page: PageSpec, previous_page: PageSpec | None = None) -> None:
    section_opener = _is_section_opener(previous_page, page)
    page_title = _extract_page_title(page)

    _draw_page_frame(canvas, page.page_number, section_opener)
    _draw_ornaments(canvas, page, section_opener)
    current_y = _draw_page_header(canvas, page, section_opener, page_title)
    _draw_page_body(canvas, page, current_y)
    _draw_footer(canvas, page.page_number)
    canvas.showPage()


def render_pdf(pages: list[PageSpec], output_path: str | Path) -> Path:
    if not pages:
        raise ValueError("pages must contain at least one approved page")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    register_brand_fonts()
    canvas = Canvas(str(output_path), pagesize=get_page_dimensions())
    canvas.setTitle("KDP Book Interior")

    previous_page: PageSpec | None = None
    for page in pages:
        render_page(canvas, page, previous_page)
        previous_page = page

    canvas.save()
    return output_path

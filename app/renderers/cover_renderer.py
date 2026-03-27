from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import CMYKColor
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

from app.core.schemas import BookBrief, MetadataSpec
from app.renderers.layout_utils import FONT_PATHS, register_brand_fonts


CoverVariant = Literal["minimalist_premium", "transformation_split", "bold_bestseller"]

BLEED = 0.125 * inch
SAFE_MARGIN = 0.25 * inch
BARCODE_WIDTH = 2.0 * inch
BARCODE_HEIGHT = 1.2 * inch
PREVIEW_DPI = 300


@dataclass(frozen=True)
class CoverDimensions:
    trim_width: float
    trim_height: float
    spine_width: float
    total_width: float
    total_height: float


@dataclass(frozen=True)
class KDPCoverSpec:
    binding_type: str
    interior_ink: str
    paper_type: str
    cover_finish: str
    reading_direction: str
    trim_size: str
    page_count: int
    bleed_inches: float
    spine_width_inches: float
    total_width_inches: float
    total_height_inches: float


@dataclass(frozen=True)
class CoverTheme:
    name: str
    left_bg: tuple[int, int, int]
    right_bg: tuple[int, int, int]
    center_glow: tuple[int, int, int]
    title: tuple[int, int, int]
    subtitle: tuple[int, int, int]
    accent: tuple[int, int, int]
    body: tuple[int, int, int]
    panel: tuple[int, int, int]
    panel_stroke: tuple[int, int, int]
    street_shadow: tuple[int, int, int]


THEMES: dict[CoverVariant, CoverTheme] = {
    "minimalist_premium": CoverTheme(
        name="Minimalist Premium",
        left_bg=(214, 211, 206),
        right_bg=(248, 246, 240),
        center_glow=(225, 236, 226),
        title=(34, 41, 42),
        subtitle=(82, 94, 96),
        accent=(123, 152, 129),
        body=(62, 69, 71),
        panel=(252, 250, 245),
        panel_stroke=(197, 201, 191),
        street_shadow=(191, 190, 187),
    ),
    "transformation_split": CoverTheme(
        name="Transformation Split",
        left_bg=(202, 203, 199),
        right_bg=(245, 248, 244),
        center_glow=(187, 214, 197),
        title=(24, 34, 36),
        subtitle=(70, 86, 89),
        accent=(87, 141, 113),
        body=(56, 65, 67),
        panel=(250, 251, 248),
        panel_stroke=(167, 186, 174),
        street_shadow=(175, 178, 172),
    ),
    "bold_bestseller": CoverTheme(
        name="Bold Bestseller",
        left_bg=(180, 184, 190),
        right_bg=(247, 250, 252),
        center_glow=(121, 174, 214),
        title=(20, 30, 38),
        subtitle=(55, 73, 87),
        accent=(34, 120, 183),
        body=(43, 53, 61),
        panel=(247, 250, 252),
        panel_stroke=(124, 161, 194),
        street_shadow=(164, 171, 181),
    ),
}


def _rgb_to_cmyk(rgb: tuple[int, int, int], alpha: float = 1.0) -> CMYKColor:
    red, green, blue = [channel / 255 for channel in rgb]
    black = 1 - max(red, green, blue)
    if black >= 1:
        return CMYKColor(0, 0, 0, 100, alpha=alpha)
    cyan = (1 - red - black) / (1 - black)
    magenta = (1 - green - black) / (1 - black)
    yellow = (1 - blue - black) / (1 - black)
    return CMYKColor(cyan * 100, magenta * 100, yellow * 100, black * 100, alpha=alpha)


def _get_font_path(font_key: str) -> str:
    font_path = FONT_PATHS.get(font_key)
    if not font_path:
        raise ValueError(f"Missing font mapping for {font_key}")
    return font_path


def _load_pil_font(font_key: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(_get_font_path(font_key), size=size)


def _parse_trim_size(trim_size: str) -> tuple[float, float]:
    cleaned = trim_size.lower().replace('"', "").strip()
    parts = cleaned.split("x")
    if len(parts) != 2:
        raise ValueError(f"Unsupported trim_size format: {trim_size}")
    width = float(parts[0].strip()) * inch
    height = float(parts[1].strip()) * inch
    return width, height


def _calculate_cover_dimensions(trim_size: str, page_count: int) -> CoverDimensions:
    trim_width, trim_height = _parse_trim_size(trim_size)
    spine_width = page_count * 0.002252 * inch
    total_width = (2 * BLEED) + (trim_width * 2) + spine_width
    total_height = (2 * BLEED) + trim_height
    return CoverDimensions(
        trim_width=trim_width,
        trim_height=trim_height,
        spine_width=spine_width,
        total_width=total_width,
        total_height=total_height,
    )


def build_kdp_cover_spec(book_brief: BookBrief, page_count: int) -> KDPCoverSpec:
    dims = _calculate_cover_dimensions(book_brief.trim_size, page_count)
    return KDPCoverSpec(
        binding_type="paperback",
        interior_ink="black_and_white",
        paper_type="white",
        cover_finish="matte_or_glossy",
        reading_direction="LTR",
        trim_size=book_brief.trim_size,
        page_count=page_count,
        bleed_inches=0.125,
        spine_width_inches=round(dims.spine_width / inch, 6),
        total_width_inches=round(dims.total_width / inch, 6),
        total_height_inches=round(dims.total_height / inch, 6),
    )


def _wrap_text_pdf(text: str, font_name: str, font_size: float, max_width: float) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if stringWidth(trial, font_name, font_size) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _wrap_text_pil(text: str, draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _front_title_parts(metadata: MetadataSpec) -> tuple[str, str]:
    title_words = metadata.title.replace("-", " ").upper().split()
    if len(title_words) >= 2:
        return title_words[0], " ".join(title_words[1:])
    return metadata.title.upper(), ""


def _variant_title_layout(variant: CoverVariant) -> dict[str, float]:
    if variant == "minimalist_premium":
        return {"title_size": 40, "subtitle_size": 12, "author_size": 10, "title_gap": 46}
    if variant == "bold_bestseller":
        return {"title_size": 52, "subtitle_size": 13, "author_size": 11, "title_gap": 54}
    return {"title_size": 46, "subtitle_size": 12, "author_size": 10.5, "title_gap": 50}


def _draw_split_background_pdf(canvas: Canvas, dims: CoverDimensions, theme: CoverTheme, variant: CoverVariant) -> None:
    width = dims.total_width
    height = dims.total_height
    left_width = width * 0.50

    canvas.setFillColor(_rgb_to_cmyk(theme.left_bg))
    canvas.rect(0, 0, left_width, height, stroke=0, fill=1)
    canvas.setFillColor(_rgb_to_cmyk(theme.right_bg))
    canvas.rect(left_width, 0, width - left_width, height, stroke=0, fill=1)

    glow_width = width * 0.18 if variant != "bold_bestseller" else width * 0.22
    glow_x = (width / 2) - (glow_width / 2)
    for index in range(18):
        alpha = max(0.04, 0.18 - (index * 0.008))
        inset = index * 12
        canvas.setFillColor(_rgb_to_cmyk(theme.center_glow, alpha=alpha))
        canvas.rect(glow_x + inset, 0, glow_width - (inset * 2), height, stroke=0, fill=1)

    street_height = height * 0.18
    canvas.setFillColor(_rgb_to_cmyk(theme.street_shadow))
    canvas.rect(0, 0, width, street_height, stroke=0, fill=1)
    canvas.setFillColor(_rgb_to_cmyk(tuple(max(0, channel - 28) for channel in theme.street_shadow)))
    street_path = canvas.beginPath()
    street_path.moveTo(0, street_height)
    street_path.curveTo(width * 0.22, street_height - 22, width * 0.38, street_height + 10, width * 0.54, street_height - 10)
    street_path.curveTo(width * 0.76, street_height - 26, width * 0.88, street_height + 6, width, street_height - 12)
    street_path.lineTo(width, 0)
    street_path.lineTo(0, 0)
    street_path.close()
    canvas.drawPath(street_path, stroke=0, fill=1)


def _draw_clutter_pdf(canvas: Canvas, dims: CoverDimensions, theme: CoverTheme, variant: CoverVariant) -> None:
    left_x = BLEED
    left_y = BLEED
    width = dims.trim_width
    height = dims.trim_height
    stroke = tuple(max(0, channel - 65) for channel in theme.body)
    fill = tuple(min(255, channel + 16) for channel in theme.left_bg)

    canvas.setStrokeColor(_rgb_to_cmyk(stroke))
    canvas.setFillColor(_rgb_to_cmyk(fill))
    canvas.setLineWidth(1.6 if variant == "bold_bestseller" else 1.1)

    objects = [
        (left_x + 64, left_y + 126, 92, 58),
        (left_x + 142, left_y + 212, 110, 68),
        (left_x + 56, left_y + 300, 82, 52),
        (left_x + 198, left_y + 112, 96, 54),
        (left_x + 128, left_y + 382, 116, 62),
    ]
    for box_x, box_y, box_w, box_h in objects:
        canvas.roundRect(box_x, box_y, box_w, box_h, 8, stroke=1, fill=1)
        canvas.line(box_x + 12, box_y + box_h - 18, box_x + box_w - 10, box_y + box_h - 18)
        canvas.line(box_x + 12, box_y + box_h - 30, box_x + box_w - 24, box_y + box_h - 30)
        canvas.line(box_x + 12, box_y + box_h - 42, box_x + box_w - 34, box_y + box_h - 42)

    cable = canvas.beginPath()
    cable.moveTo(left_x + 42, left_y + 94)
    cable.curveTo(left_x + 126, left_y + 64, left_x + 176, left_y + 144, left_x + 262, left_y + 102)
    cable.curveTo(left_x + 304, left_y + 84, left_x + 324, left_y + 120, left_x + 348, left_y + 106)
    canvas.drawPath(cable, stroke=1, fill=0)


def _draw_order_pdf(canvas: Canvas, dims: CoverDimensions, theme: CoverTheme, variant: CoverVariant) -> None:
    front_x = BLEED + dims.trim_width + dims.spine_width
    front_y = BLEED
    width = dims.trim_width
    height = dims.trim_height

    panel_x = front_x + 90
    panel_y = front_y + 122
    panel_w = width - 180
    panel_h = 246 if variant != "minimalist_premium" else 214
    canvas.setFillColor(_rgb_to_cmyk(theme.panel))
    canvas.setStrokeColor(_rgb_to_cmyk(theme.panel_stroke))
    canvas.setLineWidth(1)
    canvas.roundRect(panel_x, panel_y, panel_w, panel_h, 18, stroke=1, fill=1)

    shelf_y = panel_y + panel_h - 76
    canvas.setStrokeColor(_rgb_to_cmyk(theme.accent))
    canvas.setLineWidth(2)
    canvas.line(panel_x + 28, shelf_y, panel_x + panel_w - 28, shelf_y)
    canvas.line(panel_x + 28, shelf_y - 58, panel_x + panel_w - 28, shelf_y - 58)

    book_colors = [
        theme.accent,
        tuple(max(0, c - 38) for c in theme.accent),
        tuple(min(255, c + 28) for c in theme.accent),
        tuple(max(0, c - 56) for c in theme.body),
    ]
    cursor_x = panel_x + 42
    for color in book_colors:
        canvas.setFillColor(_rgb_to_cmyk(color))
        canvas.rect(cursor_x, shelf_y + 2, 24, 48, stroke=0, fill=1)
        canvas.rect(cursor_x + 8, shelf_y - 56, 22, 46, stroke=0, fill=1)
        cursor_x += 36

    leaf_center_x = panel_x + panel_w - 72
    leaf_center_y = panel_y + 70
    canvas.setStrokeColor(_rgb_to_cmyk(theme.accent))
    canvas.setLineWidth(1.5)
    canvas.line(leaf_center_x, leaf_center_y - 34, leaf_center_x, leaf_center_y + 22)
    for direction in [-1, 1]:
        leaf = canvas.beginPath()
        leaf.moveTo(leaf_center_x, leaf_center_y)
        leaf.curveTo(
            leaf_center_x + (18 * direction),
            leaf_center_y + 8,
            leaf_center_x + (28 * direction),
            leaf_center_y + 28,
            leaf_center_x + (10 * direction),
            leaf_center_y + 42,
        )
        canvas.drawPath(leaf, stroke=1, fill=0)


def _draw_back_panel_pdf(canvas: Canvas, dims: CoverDimensions, theme: CoverTheme, metadata: MetadataSpec, variant: CoverVariant) -> None:
    back_x = BLEED
    back_y = BLEED
    width = dims.trim_width
    height = dims.trim_height

    panel_x = back_x + 40
    panel_y = back_y + 150
    panel_w = width - 92
    panel_h = height - 286
    canvas.setFillColor(_rgb_to_cmyk(theme.panel, alpha=0.92))
    canvas.setStrokeColor(_rgb_to_cmyk(theme.panel_stroke))
    canvas.setLineWidth(1)
    canvas.roundRect(panel_x, panel_y, panel_w, panel_h, 16, stroke=1, fill=1)

    canvas.setFillColor(_rgb_to_cmyk(theme.title))
    canvas.setFont("KDPSansBold", 12 if variant == "bold_bestseller" else 10.5)
    canvas.drawString(panel_x + 22, panel_y + panel_h - 28, "RESET THE STATIC. CLEAR THE SIGNAL.")

    description = (
        "Back cover placeholder. Replace with your final sales copy, key benefits, "
        "and social proof before publishing to Amazon KDP."
    )
    canvas.setFont("KDPBody", 12)
    text_y = panel_y + panel_h - 68
    for line in _wrap_text_pdf(description, "KDPBody", 12, panel_w - 44):
        canvas.drawString(panel_x + 22, text_y, line)
        text_y -= 16

    bullets = [
        "Clear mental clutter without overcomplicated systems",
        "Use simple room-by-room reset steps",
        "Build calmer routines that feel sustainable",
    ]
    canvas.setFont("KDPSans", 10.5)
    canvas.setFillColor(_rgb_to_cmyk(theme.body))
    for bullet in bullets:
        canvas.drawString(panel_x + 24, text_y, "•")
        for idx, line in enumerate(_wrap_text_pdf(bullet, "KDPSans", 10.5, panel_w - 58)):
            canvas.drawString(panel_x + 40, text_y - (idx * 14), line)
        text_y -= 28

    barcode_x = back_x + width - BARCODE_WIDTH - 48
    barcode_y = back_y + 28
    canvas.setFillColor(_rgb_to_cmyk((255, 255, 255)))
    canvas.rect(barcode_x, barcode_y, BARCODE_WIDTH, BARCODE_HEIGHT, stroke=0, fill=1)


def _draw_spine_pdf(canvas: Canvas, dims: CoverDimensions, metadata: MetadataSpec, theme: CoverTheme) -> None:
    spine_x = BLEED + dims.trim_width
    spine_y = BLEED
    canvas.setFillColor(_rgb_to_cmyk(theme.accent))
    canvas.rect(spine_x, spine_y, dims.spine_width, dims.trim_height, stroke=0, fill=1)

    if dims.spine_width >= (79 * 0.002252 * inch):
        canvas.saveState()
        canvas.translate(spine_x + (dims.spine_width / 2), spine_y + (dims.trim_height / 2))
        canvas.rotate(90)
        canvas.setFillColor(_rgb_to_cmyk((250, 251, 248)))
        canvas.setFont("KDPSansBold", 8.5)
        canvas.drawCentredString(0, 36, metadata.author_name.upper())
        canvas.setFont("KDPSansBold", 9)
        canvas.drawCentredString(0, -6, metadata.title.upper())
        canvas.restoreState()


def _draw_front_text_pdf(canvas: Canvas, dims: CoverDimensions, metadata: MetadataSpec, theme: CoverTheme, variant: CoverVariant) -> None:
    front_x = BLEED + dims.trim_width + dims.spine_width
    front_y = BLEED
    width = dims.trim_width
    height = dims.trim_height
    safe_x = front_x + SAFE_MARGIN
    safe_y = front_y + SAFE_MARGIN
    title_1, title_2 = _front_title_parts(metadata)
    layout = _variant_title_layout(variant)

    title_x = safe_x + 34
    title_y = front_y + (height * (0.70 if variant == "minimalist_premium" else 0.64))
    canvas.setFillColor(_rgb_to_cmyk(theme.title))
    canvas.setFont("KDPSansBold", layout["title_size"])
    canvas.drawString(title_x, title_y, title_1)
    if variant == "minimalist_premium":
        canvas.setFont("KDPSansBold", layout["title_size"] - 8)
    elif variant == "bold_bestseller":
        canvas.setFont("KDPSansBold", layout["title_size"] - 4)
    else:
        canvas.setFont("KDPSansBold", layout["title_size"] - 6)
    canvas.drawString(title_x, title_y - layout["title_gap"], title_2)

    subtitle_y = title_y - layout["title_gap"] - 54
    canvas.setFillColor(_rgb_to_cmyk(theme.subtitle))
    canvas.setFont("KDPSans", layout["subtitle_size"])
    for line in _wrap_text_pdf(metadata.subtitle or "", "KDPSans", layout["subtitle_size"], width - 120):
        canvas.drawString(title_x, subtitle_y, line)
        subtitle_y -= 16

    tag_y = subtitle_y - 18
    tag_text = {
        "minimalist_premium": "MENTAL CLARITY   HOME CLARITY   CALM",
        "transformation_split": "CHAOS TO CLARITY",
        "bold_bestseller": "RESET YOUR MIND. RESET YOUR SPACE.",
    }[variant]
    canvas.setFillColor(_rgb_to_cmyk(theme.accent))
    canvas.setFont("KDPSansBold", 10.2)
    canvas.drawString(title_x, tag_y, tag_text)

    canvas.setFillColor(_rgb_to_cmyk(theme.body))
    canvas.setFont("KDPSansBold", layout["author_size"])
    canvas.drawString(title_x, safe_y + 10, metadata.author_name.upper())


def render_cover_pdf(
    book_brief: BookBrief,
    metadata: MetadataSpec,
    output_path: str | Path,
    page_count: int,
    variant: CoverVariant = "transformation_split",
) -> Path:
    if page_count < 24:
        raise ValueError("Paperback cover generation requires at least 24 pages")

    theme = THEMES[variant]
    dims = _calculate_cover_dimensions(book_brief.trim_size, page_count)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    register_brand_fonts()
    canvas = Canvas(str(output_path), pagesize=(dims.total_width, dims.total_height))
    canvas.setTitle(f"{metadata.title} Cover")

    _draw_split_background_pdf(canvas, dims, theme, variant)
    _draw_clutter_pdf(canvas, dims, theme, variant)
    _draw_order_pdf(canvas, dims, theme, variant)
    _draw_back_panel_pdf(canvas, dims, theme, metadata, variant)
    _draw_spine_pdf(canvas, dims, metadata, theme)
    _draw_front_text_pdf(canvas, dims, metadata, theme, variant)

    canvas.save()
    return output_path


def _draw_split_background_pil(draw: ImageDraw.ImageDraw, size: tuple[int, int], theme: CoverTheme, variant: CoverVariant) -> None:
    width, height = size
    left_width = width // 2
    draw.rectangle((0, 0, left_width, height), fill=theme.left_bg)
    draw.rectangle((left_width, 0, width, height), fill=theme.right_bg)
    glow_width = int(width * (0.18 if variant != "bold_bestseller" else 0.22))
    glow_x = (width - glow_width) // 2
    for index in range(16):
        inset = index * 10
        alpha = max(0.04, 0.16 - (index * 0.008))
        fill = tuple(int((channel * alpha) + (255 * (1 - alpha))) for channel in theme.center_glow)
        draw.rectangle((glow_x + inset, 0, glow_x + glow_width - inset, height), fill=fill)
    street_height = int(height * 0.18)
    draw.rectangle((0, height - street_height, width, height), fill=theme.street_shadow)


def _draw_clutter_pil(draw: ImageDraw.ImageDraw, size: tuple[int, int], theme: CoverTheme, variant: CoverVariant) -> None:
    width, height = size
    left_width = width // 2
    boxes = [
        (int(left_width * 0.08), int(height * 0.68), int(left_width * 0.23), int(height * 0.76)),
        (int(left_width * 0.20), int(height * 0.56), int(left_width * 0.40), int(height * 0.66)),
        (int(left_width * 0.08), int(height * 0.47), int(left_width * 0.19), int(height * 0.54)),
        (int(left_width * 0.30), int(height * 0.71), int(left_width * 0.48), int(height * 0.78)),
    ]
    outline = tuple(max(0, c - 50) for c in theme.body)
    fill = tuple(min(255, c + 12) for c in theme.left_bg)
    for box in boxes:
        draw.rounded_rectangle(box, radius=12, outline=outline, fill=fill, width=3 if variant == "bold_bestseller" else 2)
        for offset in [18, 34, 50]:
            draw.line((box[0] + 16, box[1] + offset, box[2] - 18, box[1] + offset), fill=outline, width=2)


def _draw_order_pil(draw: ImageDraw.ImageDraw, size: tuple[int, int], theme: CoverTheme, variant: CoverVariant) -> None:
    width, height = size
    left_width = width // 2
    front_x = left_width + int(width * 0.06)
    panel_x = front_x + 60
    panel_y = int(height * 0.50)
    panel_w = int((width // 2) * 0.55)
    panel_h = int(height * (0.19 if variant == "minimalist_premium" else 0.23))
    draw.rounded_rectangle((panel_x, panel_y, panel_x + panel_w, panel_y + panel_h), radius=18, fill=theme.panel, outline=theme.panel_stroke, width=3)
    shelf_y = panel_y + 58
    draw.line((panel_x + 24, shelf_y, panel_x + panel_w - 24, shelf_y), fill=theme.accent, width=4)
    draw.line((panel_x + 24, shelf_y + 70, panel_x + panel_w - 24, shelf_y + 70), fill=theme.accent, width=4)
    colors = [
        theme.accent,
        tuple(max(0, c - 40) for c in theme.accent),
        tuple(min(255, c + 30) for c in theme.accent),
        tuple(max(0, c - 48) for c in theme.body),
    ]
    cursor_x = panel_x + 36
    for color in colors:
        draw.rectangle((cursor_x, shelf_y - 48, cursor_x + 28, shelf_y), fill=color)
        draw.rectangle((cursor_x + 12, shelf_y + 24, cursor_x + 38, shelf_y + 70), fill=color)
        cursor_x += 44


def _draw_text_pil(
    draw: ImageDraw.ImageDraw,
    size: tuple[int, int],
    metadata: MetadataSpec,
    theme: CoverTheme,
    variant: CoverVariant,
) -> None:
    width, height = size
    safe_x = int((BLEED + SAFE_MARGIN) / inch * PREVIEW_DPI)
    safe_y = int((BLEED + SAFE_MARGIN) / inch * PREVIEW_DPI)
    front_x = width // 2 + int((0.2252 / 17.475) * width)
    title_x = front_x + 110
    title_1, title_2 = _front_title_parts(metadata)
    layout = _variant_title_layout(variant)
    title_font = _load_pil_font("KDPSansBold", int(layout["title_size"] * 4.1))
    title2_font = _load_pil_font(
        "KDPSansBold",
        int((layout["title_size"] - (8 if variant == "minimalist_premium" else 4 if variant == "bold_bestseller" else 6)) * 4.1),
    )
    subtitle_font = _load_pil_font("KDPSans", int(layout["subtitle_size"] * 4.2))
    author_font = _load_pil_font("KDPSansBold", int(layout["author_size"] * 4.0))
    tag_font = _load_pil_font("KDPSansBold", 34)

    title_y = int(height * (0.34 if variant == "minimalist_premium" else 0.38))
    draw.text((title_x, title_y), title_1, font=title_font, fill=theme.title)
    draw.text((title_x, title_y + int(layout["title_gap"] * 4.1)), title_2, font=title2_font, fill=theme.title)

    subtitle_y = title_y + int((layout["title_gap"] + 52) * 4.1)
    max_subtitle_width = (width // 2) - 220
    for line in _wrap_text_pil(metadata.subtitle or "", draw, subtitle_font, max_subtitle_width):
        draw.text((title_x, subtitle_y), line, font=subtitle_font, fill=theme.subtitle)
        subtitle_y += 56

    tag_text = {
        "minimalist_premium": "MENTAL CLARITY   HOME CLARITY   CALM",
        "transformation_split": "CHAOS TO CLARITY",
        "bold_bestseller": "RESET YOUR MIND. RESET YOUR SPACE.",
    }[variant]
    draw.text((title_x, subtitle_y + 24), tag_text, font=tag_font, fill=theme.accent)
    draw.text((title_x, height - safe_y - 56), metadata.author_name.upper(), font=author_font, fill=theme.body)

    back_font = _load_pil_font("KDPSansBold", 34)
    body_font = _load_pil_font("KDPBody", 38)
    back_x = 118
    back_y = 164
    draw.text((back_x, back_y), "RESET THE STATIC. CLEAR THE SIGNAL.", font=back_font, fill=theme.title)
    desc = "Back cover placeholder. Replace with your final sales copy, benefits, and proof points before publishing."
    body_lines = _wrap_text_pil(desc, draw, body_font, (width // 2) - 200)
    text_y = back_y + 74
    for line in body_lines:
        draw.text((back_x, text_y), line, font=body_font, fill=theme.body)
        text_y += 48


def render_cover_preview(
    book_brief: BookBrief,
    metadata: MetadataSpec,
    output_path: str | Path,
    page_count: int,
    variant: CoverVariant = "transformation_split",
) -> Path:
    if page_count < 24:
        raise ValueError("Paperback cover generation requires at least 24 pages")

    theme = THEMES[variant]
    spec = build_kdp_cover_spec(book_brief, page_count)
    width_px = int(round(spec.total_width_inches * PREVIEW_DPI))
    height_px = int(round(spec.total_height_inches * PREVIEW_DPI))
    image = Image.new("RGB", (width_px, height_px), theme.right_bg)
    draw = ImageDraw.Draw(image)

    _draw_split_background_pil(draw, image.size, theme, variant)
    _draw_clutter_pil(draw, image.size, theme, variant)
    _draw_order_pil(draw, image.size, theme, variant)
    _draw_text_pil(draw, image.size, metadata, theme, variant)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, dpi=(PREVIEW_DPI, PREVIEW_DPI))
    return output_path

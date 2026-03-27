from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


PAGE_WIDTH, PAGE_HEIGHT = letter
TOP_MARGIN = 72
BOTTOM_MARGIN = 72
OUTSIDE_MARGIN = 36
GUTTER_MARGIN = 42
HEADER_HEIGHT = 104
FOOTER_HEIGHT = 44
KDP_MIN_FONT_SIZE = 7
INTERIOR_BLEED = False


FONT_PATHS = {
    "KDPTitle": "C:/Windows/Fonts/georgia.ttf",
    "KDPTitleBold": "C:/Windows/Fonts/georgiab.ttf",
    "KDPBody": "C:/Windows/Fonts/BOOKOS.TTF",
    "KDPBodyBold": "C:/Windows/Fonts/BOOKOSB.TTF",
    "KDPSans": "C:/Windows/Fonts/bahnschrift.ttf",
    "KDPSansBold": "C:/Windows/Fonts/segoeuib.ttf",
}


@dataclass(frozen=True)
class KDPInteriorSpec:
    trim_width_inches: float
    trim_height_inches: float
    page_count: int
    bleed: bool
    min_top_bottom_margin_inches: float
    min_outside_margin_inches: float
    min_gutter_margin_inches: float
    actual_top_bottom_margin_inches: float
    actual_outside_margin_inches: float
    actual_gutter_margin_inches: float
    minimum_font_size_pt: int
    margins_meet_kdp_minimums: bool


def register_brand_fonts() -> None:
    registered = set(pdfmetrics.getRegisteredFontNames())

    for font_name, font_path in FONT_PATHS.items():
        if font_name in registered:
            continue
        if Path(font_path).exists():
            pdfmetrics.registerFont(TTFont(font_name, font_path))


def get_page_dimensions() -> tuple[float, float]:
    return PAGE_WIDTH, PAGE_HEIGHT


def _minimum_gutter_margin_inches(page_count: int) -> float:
    if page_count <= 150:
        return 0.375
    if page_count <= 300:
        return 0.5
    if page_count <= 500:
        return 0.625
    if page_count <= 700:
        return 0.75
    return 0.875


def build_kdp_interior_spec(page_count: int) -> KDPInteriorSpec:
    min_top_bottom = 0.375 if INTERIOR_BLEED else 0.25
    min_outside = 0.375 if INTERIOR_BLEED else 0.25
    min_gutter = _minimum_gutter_margin_inches(page_count)

    actual_top_bottom = round(TOP_MARGIN / inch, 6)
    actual_outside = round(OUTSIDE_MARGIN / inch, 6)
    actual_gutter = round(GUTTER_MARGIN / inch, 6)

    return KDPInteriorSpec(
        trim_width_inches=round(PAGE_WIDTH / inch, 6),
        trim_height_inches=round(PAGE_HEIGHT / inch, 6),
        page_count=page_count,
        bleed=INTERIOR_BLEED,
        min_top_bottom_margin_inches=min_top_bottom,
        min_outside_margin_inches=min_outside,
        min_gutter_margin_inches=min_gutter,
        actual_top_bottom_margin_inches=actual_top_bottom,
        actual_outside_margin_inches=actual_outside,
        actual_gutter_margin_inches=actual_gutter,
        minimum_font_size_pt=KDP_MIN_FONT_SIZE,
        margins_meet_kdp_minimums=(
            actual_top_bottom >= min_top_bottom
            and actual_outside >= min_outside
            and actual_gutter >= min_gutter
        ),
    )


def get_content_bounds(page_number: int) -> dict[str, float]:
    is_left_page = page_number % 2 == 0
    left_margin = OUTSIDE_MARGIN if is_left_page else GUTTER_MARGIN
    right_margin = GUTTER_MARGIN if is_left_page else OUTSIDE_MARGIN
    left = left_margin
    right = PAGE_WIDTH - right_margin
    top = PAGE_HEIGHT - TOP_MARGIN
    bottom = BOTTOM_MARGIN

    return {
        "left": left,
        "right": right,
        "top": top,
        "bottom": bottom,
        "width": right - left,
        "header_top": top,
        "header_bottom": top - HEADER_HEIGHT,
        "footer_top": bottom + FOOTER_HEIGHT,
        "center_x": (left + right) / 2,
    }


def writing_line_positions(start_y: float, bottom_y: float, spacing: float) -> list[float]:
    positions: list[float] = []
    current_y = start_y

    while current_y > bottom_y:
        positions.append(current_y)
        current_y -= spacing

    return positions

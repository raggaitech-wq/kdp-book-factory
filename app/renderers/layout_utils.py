from __future__ import annotations

from reportlab.lib.pagesizes import letter


PAGE_WIDTH, PAGE_HEIGHT = letter
LEFT_MARGIN = 54
RIGHT_MARGIN = 54
TOP_MARGIN = 54
BOTTOM_MARGIN = 54
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN


def get_page_dimensions() -> tuple[float, float]:
    return PAGE_WIDTH, PAGE_HEIGHT


def get_content_bounds() -> dict[str, float]:
    return {
        "left": LEFT_MARGIN,
        "right": PAGE_WIDTH - RIGHT_MARGIN,
        "top": PAGE_HEIGHT - TOP_MARGIN,
        "bottom": BOTTOM_MARGIN,
        "width": CONTENT_WIDTH,
    }


def next_line_y(current_y: float, line_height: float) -> float:
    return current_y - line_height


def writing_line_positions(start_y: float, bottom_y: float, spacing: float) -> list[float]:
    positions: list[float] = []
    current_y = start_y

    while current_y > bottom_y:
        positions.append(current_y)
        current_y -= spacing

    return positions

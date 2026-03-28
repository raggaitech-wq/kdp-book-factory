from __future__ import annotations

import html
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import BaseDocTemplate, Frame, PageBreak, PageTemplate, Paragraph, Spacer

from app.renderers.layout_utils import register_brand_fonts


PAGE_WIDTH = 17.25 * inch
PAGE_HEIGHT = 11.25 * inch
TOP_MARGIN = 0.75 * inch
BOTTOM_MARGIN = 0.75 * inch
INSIDE_MARGIN = 0.875 * inch
OUTSIDE_MARGIN = 0.5 * inch

TEXT_COLOR = HexColor("#22201c")
META_COLOR = HexColor("#7a7064")
RULE_COLOR = HexColor("#ddd5c9")
ACCENT_COLOR = HexColor("#c8bcad")
SOFT_COLOR = HexColor("#eee7dd")


@dataclass(frozen=True)
class PlannerExportSpec:
    trim_width_inches: float = 17.0
    trim_height_inches: float = 11.0
    page_width_with_bleed_inches: float = 17.25
    page_height_with_bleed_inches: float = 11.25
    bleed_inches: float = 0.125
    top_margin_inches: float = 0.75
    bottom_margin_inches: float = 0.75
    inside_margin_inches: float = 0.875
    outside_margin_inches: float = 0.5


class PlannerDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str | Path) -> None:
        content_width = PAGE_WIDTH - INSIDE_MARGIN - OUTSIDE_MARGIN
        content_height = PAGE_HEIGHT - TOP_MARGIN - BOTTOM_MARGIN
        odd_frame = Frame(INSIDE_MARGIN, BOTTOM_MARGIN, content_width, content_height, id="odd")
        even_frame = Frame(OUTSIDE_MARGIN, BOTTOM_MARGIN, content_width, content_height, id="even")
        super().__init__(str(filename), pagesize=(PAGE_WIDTH, PAGE_HEIGHT))
        self.addPageTemplates(
            [
                PageTemplate(id="odd", frames=[odd_frame], onPage=self._draw_page_frame),
                PageTemplate(id="even", frames=[even_frame], onPage=self._draw_page_frame),
            ]
        )

    def handle_pageBegin(self) -> None:
        self._handle_pageBegin()
        self._handle_nextPageTemplate("even" if self.page % 2 == 1 else "odd")

    def _draw_page_frame(self, canvas, doc) -> None:  # type: ignore[no-untyped-def]
        page_number = canvas.getPageNumber()
        is_even = page_number % 2 == 0
        outer_x = 18 if is_even else PAGE_WIDTH - 18

        canvas.saveState()
        canvas.setStrokeColor(SOFT_COLOR)
        canvas.setLineWidth(0.6)
        canvas.line(outer_x, 34, outer_x, PAGE_HEIGHT - 34)

        canvas.setStrokeColor(ACCENT_COLOR)
        canvas.setLineWidth(0.4)
        if is_even:
            canvas.line(18, PAGE_HEIGHT - 26, 40, PAGE_HEIGHT - 26)
            canvas.line(18, 26, 36, 26)
        else:
            canvas.line(PAGE_WIDTH - 18, PAGE_HEIGHT - 26, PAGE_WIDTH - 40, PAGE_HEIGHT - 26)
            canvas.line(PAGE_WIDTH - 18, 26, PAGE_WIDTH - 36, 26)

        if page_number > 1:
            canvas.setFillColor(META_COLOR)
            canvas.setFont("Helvetica", 10)
            canvas.drawCentredString(PAGE_WIDTH / 2, 0.42 * inch, str(page_number))
        canvas.restoreState()


def _font(preferred: str, fallback: str) -> str:
    from reportlab.pdfbase import pdfmetrics

    if preferred in pdfmetrics.getRegisteredFontNames():
        return preferred
    return fallback


def _styles() -> dict[str, ParagraphStyle]:
    register_brand_fonts()
    sample = getSampleStyleSheet()
    title_font = _font("KDPTitleBold", "Times-Bold")
    body_font = _font("KDPBody", "Times-Roman")
    sans_font = _font("KDPSans", "Helvetica")
    sans_bold = _font("KDPSansBold", "Helvetica-Bold")
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=sample["Title"],
            fontName=title_font,
            fontSize=28,
            leading=34,
            textColor=TEXT_COLOR,
            alignment=1,
            spaceAfter=12,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=15,
            leading=22,
            textColor=META_COLOR,
            alignment=1,
            spaceAfter=18,
        ),
        "section_divider_label": ParagraphStyle(
            "SectionDividerLabel",
            parent=sample["Heading1"],
            fontName=sans_bold,
            fontSize=14,
            leading=18,
            textColor=META_COLOR,
            alignment=1,
            spaceAfter=8,
        ),
        "section_divider_title": ParagraphStyle(
            "SectionDividerTitle",
            parent=sample["Heading1"],
            fontName=title_font,
            fontSize=26,
            leading=32,
            textColor=TEXT_COLOR,
            alignment=1,
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=sample["Heading1"],
            fontName=title_font,
            fontSize=22,
            leading=28,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=sample["Heading2"],
            fontName=sans_bold,
            fontSize=12,
            leading=16,
            textColor=META_COLOR,
            spaceAfter=8,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=12,
            leading=18,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "list": ParagraphStyle(
            "List",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=11.6,
            leading=17,
            textColor=TEXT_COLOR,
            leftIndent=16,
            spaceAfter=6,
        ),
        "meta": ParagraphStyle(
            "Meta",
            parent=sample["BodyText"],
            fontName=sans_font,
            fontSize=11,
            leading=16,
            textColor=META_COLOR,
            spaceAfter=10,
        ),
    }


def _normalize(text: str) -> str:
    escaped = html.escape(text.strip(), quote=False)
    escaped = escaped.replace("**", "")
    return escaped


def _draw_writing_lines(story: list[object], count: int = 5) -> None:
    for _ in range(count):
        story.append(Paragraph("_" * 88, _styles()["meta"]))


def _add_page_heading(story: list[object], title: str, subtitle: str | None, styles: dict[str, ParagraphStyle]) -> None:
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(_normalize(title), styles["h1"]))
    if subtitle:
        story.append(Paragraph(_normalize(subtitle), styles["h2"]))
    story.append(Spacer(1, 4))


def _parse_planner(markdown_text: str) -> list[object]:
    styles = _styles()
    story: list[object] = []
    lines = markdown_text.splitlines()
    i = 0
    current_mode = "normal"
    page_title: str | None = None
    page_subtitle: str | None = None

    while i < len(lines):
        stripped = lines[i].strip()

        if not stripped:
            i += 1
            continue

        if stripped in {"[TITLE PAGE]", "[INTRODUCTION PAGE]", "[PAGE]", "[FINAL PAGE]"}:
            if story:
                story.append(PageBreak())
            current_mode = stripped
            page_title = None
            page_subtitle = None
            i += 1
            continue

        if stripped == "[SECTION DIVIDER]":
            if story:
                story.append(PageBreak())
            current_mode = stripped
            page_title = None
            page_subtitle = None
            i += 1
            continue

        if stripped.startswith("# "):
            text = stripped[2:]
            if current_mode == "[TITLE PAGE]":
                story.append(Spacer(1, 2.2 * inch))
                story.append(Paragraph(_normalize(text), styles["cover_title"]))
                story.append(Spacer(1, 8))
                story.append(Paragraph("______________________________", styles["meta"]))
            elif current_mode == "[SECTION DIVIDER]":
                story.append(Spacer(1, 2.0 * inch))
                story.append(Paragraph(_normalize(text), styles["section_divider_label"]))
            else:
                page_title = text
                _add_page_heading(story, text, None, styles)
            i += 1
            continue

        if stripped.startswith("## "):
            text = stripped[3:]
            if current_mode == "[TITLE PAGE]":
                story.append(Paragraph(_normalize(text), styles["cover_subtitle"]))
            elif current_mode == "[SECTION DIVIDER]":
                story.append(Paragraph(_normalize(text), styles["section_divider_title"]))
                story.append(Spacer(1, 8))
                story.append(Paragraph("______________________________", styles["meta"]))
            else:
                story.append(Paragraph(_normalize(text), styles["h2"]))
            i += 1
            continue

        if stripped.startswith("**") and stripped.endswith("**"):
            story.append(Paragraph(_normalize(stripped), styles["meta"]))
            i += 1
            continue

        if stripped.startswith("- "):
            story.append(Paragraph(_normalize(stripped), styles["list"]))
            i += 1
            continue

        if stripped[0].isdigit() and ". " in stripped:
            story.append(Paragraph(_normalize(stripped), styles["list"]))
            i += 1
            continue

        if set(stripped) == {"_"}:
            story.append(Paragraph(_normalize(stripped), styles["meta"]))
            i += 1
            continue

        story.append(Paragraph(_normalize(stripped), styles["body"]))
        i += 1

    return story


def render_planner_pdf(markdown_text: str, output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = PlannerDocTemplate(output_path)
    story = _parse_planner(markdown_text)
    if not story:
        raise ValueError("planner markdown must not be empty")
    doc.build(story)
    return output_path

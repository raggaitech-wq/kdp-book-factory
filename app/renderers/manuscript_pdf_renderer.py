from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import inch
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    ListFlowable,
    ListItem,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
)

from app.renderers.layout_utils import register_brand_fonts


PAGE_WIDTH = 6 * inch
PAGE_HEIGHT = 9 * inch
TOP_MARGIN = 0.75 * inch
BOTTOM_MARGIN = 0.75 * inch
INSIDE_MARGIN = 0.875 * inch
OUTSIDE_MARGIN = 0.5 * inch

TEXT_COLOR = HexColor("#221f1b")
META_COLOR = HexColor("#746a5f")
RULE_COLOR = HexColor("#ddd5ca")
EDGE_COLOR = HexColor("#ebe4da")
ACCENT_COLOR = HexColor("#c8bbac")

SPECIAL_BLOCK_LABELS = {"Micro-Step:", "Try This:", "Low-Energy Option:", "Reset:"}


@dataclass(frozen=True)
class ManuscriptExportSpec:
    trim_width_inches: float = 6.0
    trim_height_inches: float = 9.0
    top_margin_inches: float = 0.75
    bottom_margin_inches: float = 0.75
    inside_margin_inches: float = 0.875
    outside_margin_inches: float = 0.5


class PremiumDivider(Flowable):
    def __init__(self, width: float = 180, centered: bool = False, ornament: bool = False) -> None:
        super().__init__()
        self.divider_width = width
        self.centered = centered
        self.ornament = ornament
        self.height = 12

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        return availWidth, self.height

    def draw(self) -> None:
        canvas = self.canv
        y = self.height / 2
        start_x = (self.width - self.divider_width) / 2 if self.centered else 0
        end_x = start_x + self.divider_width

        canvas.saveState()
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.55)

        if self.ornament:
            ornament = "."
            ornament_width = stringWidth(ornament, "Helvetica", 7) + 10
            mid_x = start_x + (self.divider_width / 2)
            canvas.line(start_x, y, mid_x - (ornament_width / 2), y)
            canvas.line(mid_x + (ornament_width / 2), y, end_x, y)
            canvas.setFillColor(ACCENT_COLOR)
            canvas.setFont("Helvetica", 7)
            canvas.drawCentredString(mid_x, y - 2.6, ornament)
        else:
            canvas.line(start_x, y, end_x, y)

        canvas.restoreState()


class SpecialBlock(Flowable):
    def __init__(self, label: str, paragraphs: list[str], styles: dict[str, ParagraphStyle]) -> None:
        super().__init__()
        self.label = label
        self.styles = styles
        self.paragraphs = [Paragraph(_normalize_inline(text), styles["special_body"]) for text in paragraphs if text]
        self._parts: list[tuple[Paragraph, float, float, float]] = []
        self._height = 0.0

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        inner_width = availWidth - 8
        self._parts = []
        y_cursor = 8.0

        label = Paragraph(_normalize_inline(self.label), self.styles["special_label"])
        _, label_height = label.wrap(inner_width, availHeight)
        self._parts.append((label, 4, y_cursor, label_height))
        y_cursor += label_height + 3

        for paragraph in self.paragraphs:
            _, paragraph_height = paragraph.wrap(inner_width, availHeight)
            self._parts.append((paragraph, 4, y_cursor, paragraph_height))
            y_cursor += paragraph_height + 4

        self._height = y_cursor + 8
        return availWidth, self._height

    def draw(self) -> None:
        canvas = self.canv
        canvas.saveState()
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.5)
        canvas.line(0, self._height - 3, self.width, self._height - 3)
        canvas.line(0, 3, self.width, 3)
        for flowable, x, top_offset, flow_height in self._parts:
            flowable.drawOn(canvas, x, self._height - top_offset - flow_height)
        canvas.restoreState()


class RunningHeadMarker(Flowable):
    def __init__(self, text: str = "", suppress: bool = False) -> None:
        super().__init__()
        self.text = text
        self.suppress = suppress

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        return 0, 0

    def draw(self) -> None:
        return


class ManuscriptDocTemplate(BaseDocTemplate):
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
        self._running_head = ""
        self._suppress_running_head = False

    def handle_pageBegin(self) -> None:
        self._handle_pageBegin()
        self._handle_nextPageTemplate("even" if self.page % 2 == 1 else "odd")

    def afterFlowable(self, flowable) -> None:  # type: ignore[no-untyped-def]
        if isinstance(flowable, RunningHeadMarker):
            self._running_head = flowable.text
            self._suppress_running_head = flowable.suppress

    def _draw_page_frame(self, canvas, doc) -> None:  # type: ignore[no-untyped-def]
        page_number = canvas.getPageNumber()
        is_even = page_number % 2 == 0
        outer_x = 14 if is_even else PAGE_WIDTH - 14

        canvas.saveState()
        canvas.setStrokeColor(EDGE_COLOR)
        canvas.setLineWidth(0.4)
        canvas.line(outer_x, 36, outer_x, PAGE_HEIGHT - 36)

        canvas.setStrokeColor(ACCENT_COLOR)
        canvas.setLineWidth(0.3)
        if is_even:
            canvas.line(14, PAGE_HEIGHT - 28, 30, PAGE_HEIGHT - 28)
            canvas.line(14, 28, 28, 28)
        else:
            canvas.line(PAGE_WIDTH - 14, PAGE_HEIGHT - 28, PAGE_WIDTH - 30, PAGE_HEIGHT - 28)
            canvas.line(PAGE_WIDTH - 14, 28, PAGE_WIDTH - 28, 28)

        if page_number > 4 and not self._suppress_running_head and self._running_head:
            header_y = PAGE_HEIGHT - 0.48 * inch
            canvas.setStrokeColor(RULE_COLOR)
            canvas.setLineWidth(0.35)
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(META_COLOR)

            if is_even:
                canvas.line(OUTSIDE_MARGIN, header_y - 5, OUTSIDE_MARGIN + 72, header_y - 5)
                canvas.drawString(OUTSIDE_MARGIN, header_y, self._running_head[:48])
            else:
                canvas.line(PAGE_WIDTH - OUTSIDE_MARGIN - 72, header_y - 5, PAGE_WIDTH - OUTSIDE_MARGIN, header_y - 5)
                text = self._running_head[:48]
                text_width = stringWidth(text, "Helvetica", 8)
                canvas.drawString(PAGE_WIDTH - OUTSIDE_MARGIN - text_width, header_y, text)

        if page_number > 2:
            canvas.setFillColor(META_COLOR)
            canvas.setFont("Helvetica", 9)
            canvas.drawCentredString(PAGE_WIDTH / 2, 0.4 * inch, str(page_number))

        canvas.restoreState()


def _font(preferred: str, fallback: str) -> str:
    from reportlab.pdfbase import pdfmetrics

    if preferred in pdfmetrics.getRegisteredFontNames():
        return preferred
    return fallback


def _build_styles() -> dict[str, ParagraphStyle]:
    register_brand_fonts()
    sample = getSampleStyleSheet()
    title_font = _font("KDPTitleBold", "Times-Bold")
    body_font = _font("KDPBody", "Times-Roman")
    sans_font = _font("KDPSans", "Helvetica")
    sans_bold = _font("KDPSansBold", "Helvetica-Bold")

    return {
        "title_page_title": ParagraphStyle(
            "TitlePageTitle",
            parent=sample["Title"],
            fontName=title_font,
            fontSize=22,
            leading=28,
            alignment=TA_CENTER,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "title_page_subtitle": ParagraphStyle(
            "TitlePageSubtitle",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=12,
            leading=18,
            alignment=TA_CENTER,
            textColor=META_COLOR,
            spaceAfter=18,
        ),
        "title_page_author": ParagraphStyle(
            "TitlePageAuthor",
            parent=sample["BodyText"],
            fontName=sans_bold,
            fontSize=11.5,
            leading=16,
            alignment=TA_CENTER,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "chapter_label": ParagraphStyle(
            "ChapterLabel",
            parent=sample["Heading1"],
            fontName=sans_bold,
            fontSize=10.2,
            leading=13,
            textColor=META_COLOR,
            spaceBefore=8,
            spaceAfter=6,
            uppercase=True,
        ),
        "chapter_title": ParagraphStyle(
            "ChapterTitle",
            parent=sample["Heading2"],
            fontName=title_font,
            fontSize=19.5,
            leading=24,
            textColor=TEXT_COLOR,
            spaceBefore=2,
            spaceAfter=6,
        ),
        "section": ParagraphStyle(
            "Section",
            parent=sample["Heading3"],
            fontName=sans_bold,
            fontSize=10.8,
            leading=14,
            textColor=TEXT_COLOR,
            spaceBefore=10,
            spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=10.5,
            leading=15,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "center_meta": ParagraphStyle(
            "CenterMeta",
            parent=sample["BodyText"],
            fontName=sans_font,
            fontSize=9.25,
            leading=13.5,
            alignment=TA_CENTER,
            textColor=META_COLOR,
            spaceAfter=12,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=10.4,
            leading=14.8,
            textColor=TEXT_COLOR,
            leftIndent=12,
        ),
        "special_label": ParagraphStyle(
            "SpecialLabel",
            parent=sample["BodyText"],
            fontName=sans_bold,
            fontSize=9.3,
            leading=11.8,
            textColor=META_COLOR,
        ),
        "special_body": ParagraphStyle(
            "SpecialBody",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=10.1,
            leading=14.2,
            textColor=TEXT_COLOR,
            spaceAfter=3,
        ),
    }


def _escape(text: str) -> str:
    return html.escape(text.strip(), quote=False)


def _normalize_inline(text: str) -> str:
    normalized = _escape(text)
    normalized = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", normalized)
    normalized = re.sub(r"\*(.+?)\*", r"<i>\1</i>", normalized)
    return normalized


def _flush_paragraph(buffer: list[str], story: list[object], styles: dict[str, ParagraphStyle]) -> None:
    if not buffer:
        return
    text = " ".join(line.strip() for line in buffer if line.strip())
    if text:
        story.append(Paragraph(_normalize_inline(text), styles["body"]))
    buffer.clear()


def _build_bullet_list(
    items: list[str],
    styles: dict[str, ParagraphStyle],
    bullet_type: str = "bullet",
) -> ListFlowable:
    flow_items = [
        ListItem(Paragraph(_normalize_inline(item), styles["bullet"]), leftIndent=10)
        for item in items
    ]
    return ListFlowable(
        flow_items,
        bulletType=bullet_type,
        start="1" if bullet_type == "1" else None,
        leftIndent=14,
        bulletFontName=styles["bullet"].fontName,
        bulletFontSize=styles["bullet"].fontSize,
    )


def _flush_special_block(
    label: str | None,
    content: list[str],
    story: list[object],
    styles: dict[str, ParagraphStyle],
) -> tuple[str | None, list[str]]:
    if label and content:
        story.append(Spacer(1, 2))
        story.append(SpecialBlock(label, content, styles))
        story.append(Spacer(1, 8))
    return None, []


def _parse_markdown(markdown_text: str) -> list[object]:
    styles = _build_styles()
    story: list[object] = []
    paragraph_buffer: list[str] = []
    special_label: str | None = None
    special_content: list[str] = []
    lines = markdown_text.splitlines()
    index = 0
    title_page_mode = False
    just_inserted_page_break = False
    pending_running_head_release = False

    while index < len(lines):
        stripped = lines[index].strip()

        if stripped == "[PAGEBREAK]":
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            story.append(PageBreak())
            story.append(RunningHeadMarker("", suppress=True))
            title_page_mode = False
            just_inserted_page_break = True
            pending_running_head_release = False
            index += 1
            continue

        if not stripped:
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            index += 1
            continue

        if stripped == "---":
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            story.append(Spacer(1, 8))
            story.append(PremiumDivider(width=150, centered=True, ornament=True))
            story.append(Spacer(1, 8))
            index += 1
            continue

        if stripped == "[TITLE_PAGE]":
            title_page_mode = True
            story.append(RunningHeadMarker("", suppress=True))
            index += 1
            continue

        if title_page_mode and stripped.startswith("# "):
            story.append(Spacer(1, 2.18 * inch))
            story.append(Paragraph(_normalize_inline(stripped[2:]), styles["title_page_title"]))
            story.append(Spacer(1, 6))
            story.append(PremiumDivider(width=110, centered=True))
            story.append(Spacer(1, 12))
            index += 1
            continue

        if title_page_mode and stripped.startswith("## "):
            story.append(Paragraph(_normalize_inline(stripped[3:]), styles["title_page_subtitle"]))
            index += 1
            continue

        if title_page_mode and stripped.startswith("**") and stripped.endswith("**"):
            story.append(Spacer(1, 0.4 * inch))
            story.append(Paragraph(_normalize_inline(stripped), styles["title_page_author"]))
            index += 1
            continue

        if stripped.startswith("# "):
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            if story and not just_inserted_page_break:
                story.append(PageBreak())
            story.append(Spacer(1, 0.34 * inch))
            story.append(RunningHeadMarker(stripped[2:], suppress=True))
            story.append(Paragraph(_normalize_inline(stripped[2:]), styles["chapter_label"]))
            just_inserted_page_break = False
            pending_running_head_release = True
            index += 1
            continue

        if stripped.startswith("## "):
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            story.append(RunningHeadMarker(stripped[3:], suppress=True))
            story.append(Paragraph(_normalize_inline(stripped[3:]), styles["chapter_title"]))
            story.append(Spacer(1, 2))
            story.append(PremiumDivider(width=140, centered=False))
            story.append(Spacer(1, 10))
            just_inserted_page_break = False
            pending_running_head_release = True
            index += 1
            continue

        if stripped.startswith("### "):
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            label_text = stripped[4:].strip()
            if label_text in SPECIAL_BLOCK_LABELS:
                special_label = label_text
                special_content = []
            else:
                story.append(Paragraph(_normalize_inline(label_text), styles["section"]))
                story.append(PremiumDivider(width=104))
                story.append(Spacer(1, 5))
            just_inserted_page_break = False
            index += 1
            continue

        if re.match(r"^\d+\.\s+", stripped):
            _flush_paragraph(paragraph_buffer, story, styles)
            if special_label:
                while index < len(lines):
                    match = re.match(r"^\d+\.\s+(.*)$", lines[index].strip())
                    if not match:
                        break
                    special_content.append(match.group(1).strip())
                    index += 1
                just_inserted_page_break = False
                continue
            numbered_items: list[str] = []
            while index < len(lines):
                match = re.match(r"^\d+\.\s+(.*)$", lines[index].strip())
                if not match:
                    break
                numbered_items.append(match.group(1).strip())
                index += 1
            story.append(_build_bullet_list(numbered_items, styles, bullet_type="1"))
            story.append(Spacer(1, 6))
            just_inserted_page_break = False
            continue

        if stripped.startswith("- "):
            _flush_paragraph(paragraph_buffer, story, styles)
            if special_label:
                while index < len(lines):
                    current = lines[index].strip()
                    if not current.startswith("- "):
                        break
                    special_content.append(current[2:].strip())
                    index += 1
                just_inserted_page_break = False
                continue
            bullet_items: list[str] = []
            while index < len(lines):
                current = lines[index].strip()
                if not current.startswith("- "):
                    break
                bullet_items.append(current[2:].strip())
                index += 1
            story.append(_build_bullet_list(bullet_items, styles))
            story.append(Spacer(1, 6))
            just_inserted_page_break = False
            continue

        if stripped.startswith("*") and stripped.endswith("*"):
            _flush_paragraph(paragraph_buffer, story, styles)
            special_label, special_content = _flush_special_block(
                special_label, special_content, story, styles
            )
            story.append(Paragraph(_normalize_inline(stripped), styles["center_meta"]))
            just_inserted_page_break = False
            index += 1
            continue

        if special_label:
            special_content.append(stripped)
            just_inserted_page_break = False
            index += 1
            continue

        if pending_running_head_release:
            story.append(RunningHeadMarker("", suppress=False))
            pending_running_head_release = False

        paragraph_buffer.append(stripped)
        just_inserted_page_break = False
        index += 1

    _flush_paragraph(paragraph_buffer, story, styles)
    _flush_special_block(special_label, special_content, story, styles)
    return story


def render_manuscript_pdf(markdown_text: str, output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = ManuscriptDocTemplate(output_path)
    story = _parse_markdown(markdown_text)
    if not story:
        raise ValueError("manuscript markdown must not be empty")

    doc.build(story)
    return output_path

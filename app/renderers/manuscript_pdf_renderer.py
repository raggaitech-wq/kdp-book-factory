from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ContentStream, DecodedStreamObject, NameObject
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


TEXT_COLOR = HexColor("#221f1b")
META_COLOR = HexColor("#746a5f")
RULE_COLOR = HexColor("#ddd5ca")
EDGE_COLOR = HexColor("#ebe4da")
ACCENT_COLOR = HexColor("#c8bbac")
DOT_COLOR = HexColor("#cbc3b7")
ORNAMENT_COLOR = HexColor("#d9d2c8")
SOFT_FILL_COLOR = HexColor("#f8f4ee")

SPECIAL_BLOCK_LABELS = {"Micro-Step:", "Try This:", "Low-Energy Option:", "Reset:"}


@dataclass(frozen=True)
class ManuscriptExportSpec:
    trim_width_inches: float = 6.0
    trim_height_inches: float = 9.0
    page_width_with_bleed_inches: float = 6.0
    page_height_with_bleed_inches: float = 9.0
    bleed_inches: float = 0.0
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
        divider_font = _font("KDPSans", "Helvetica")

        canvas.saveState()
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.55)

        if self.ornament:
            ornament = "."
            ornament_width = stringWidth(ornament, divider_font, 7) + 10
            mid_x = start_x + (self.divider_width / 2)
            canvas.line(start_x, y, mid_x - (ornament_width / 2), y)
            canvas.line(mid_x + (ornament_width / 2), y, end_x, y)
            canvas.setFillColor(ACCENT_COLOR)
            canvas.setFont(divider_font, 7)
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


class PageKindMarker(Flowable):
    def __init__(self, kind: str) -> None:
        super().__init__()
        self.kind = kind

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        return 0, 0

    def draw(self) -> None:
        return


class DottedWritingLine(Flowable):
    def __init__(self, prefix: str = "", line_width_ratio: float = 1.0) -> None:
        super().__init__()
        self.prefix = prefix
        self.line_width_ratio = max(0.25, min(line_width_ratio, 1.0))
        self.height = 24

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        return availWidth, self.height

    def draw(self) -> None:
        canvas = self.canv
        canvas.saveState()
        y = 8
        prefix_width = 0.0
        sans_font = _font("KDPSans", "Helvetica")
        if self.prefix:
            canvas.setFillColor(META_COLOR)
            canvas.setFont(sans_font, 9)
            canvas.drawString(0, y + 1, self.prefix)
            prefix_width = stringWidth(self.prefix, sans_font, 9) + 10

        start_x = prefix_width
        end_x = start_x + ((self.width - start_x) * self.line_width_ratio)
        canvas.setStrokeColor(DOT_COLOR)
        canvas.setLineWidth(0.8)
        canvas.setDash(0.8, 2.6)
        canvas.line(start_x, y, end_x, y)
        canvas.restoreState()


class SoftPanel(Flowable):
    def __init__(self, body: Flowable, top_padding: float = 10, bottom_padding: float = 10) -> None:
        super().__init__()
        self.body = body
        self.top_padding = top_padding
        self.bottom_padding = bottom_padding
        self._body_height = 0.0

    def wrap(self, availWidth: float, availHeight: float) -> tuple[float, float]:
        self.width = availWidth
        _, self._body_height = self.body.wrap(availWidth - 12, availHeight)
        self.height = self.top_padding + self._body_height + self.bottom_padding
        return availWidth, self.height

    def draw(self) -> None:
        canvas = self.canv
        canvas.saveState()
        top_y = self.height - 2
        bottom_y = 2
        canvas.setStrokeColor(RULE_COLOR)
        canvas.setLineWidth(0.45)
        canvas.line(0, top_y, self.width, top_y)
        canvas.line(0, bottom_y, self.width, bottom_y)
        self.body.drawOn(canvas, 6, self.bottom_padding)
        canvas.restoreState()


class ManuscriptDocTemplate(BaseDocTemplate):
    def __init__(self, filename: str | Path, export_spec: ManuscriptExportSpec) -> None:
        self.export_spec = export_spec
        self.page_width = export_spec.page_width_with_bleed_inches * inch
        self.page_height = export_spec.page_height_with_bleed_inches * inch
        self.bleed = export_spec.bleed_inches * inch
        self.top_margin = export_spec.top_margin_inches * inch
        self.bottom_margin = export_spec.bottom_margin_inches * inch
        self.inside_margin = export_spec.inside_margin_inches * inch
        self.outside_margin = export_spec.outside_margin_inches * inch

        content_width = (export_spec.trim_width_inches - export_spec.inside_margin_inches - export_spec.outside_margin_inches) * inch
        content_height = (export_spec.trim_height_inches - export_spec.top_margin_inches - export_spec.bottom_margin_inches) * inch
        odd_frame = Frame(self.inside_margin, self.bleed + self.bottom_margin, content_width, content_height, id="odd")
        even_frame = Frame(self.bleed + self.outside_margin, self.bleed + self.bottom_margin, content_width, content_height, id="even")
        super().__init__(str(filename), pagesize=(self.page_width, self.page_height))
        self.addPageTemplates(
            [
                PageTemplate(id="odd", frames=[odd_frame], onPage=self._draw_page_frame, onPageEnd=self._draw_page_finish),
                PageTemplate(id="even", frames=[even_frame], onPage=self._draw_page_frame, onPageEnd=self._draw_page_finish),
            ]
        )
        self._running_head = ""
        self._suppress_running_head = False
        self._page_kind = "content"

    def handle_pageBegin(self) -> None:
        self._handle_pageBegin()
        self._handle_nextPageTemplate("even" if self.page % 2 == 1 else "odd")

    def afterFlowable(self, flowable) -> None:  # type: ignore[no-untyped-def]
        if isinstance(flowable, RunningHeadMarker):
            self._running_head = flowable.text
            self._suppress_running_head = flowable.suppress
        if isinstance(flowable, PageKindMarker):
            self._page_kind = flowable.kind

    def _draw_page_frame(self, canvas, doc) -> None:  # type: ignore[no-untyped-def]
        page_number = canvas.getPageNumber()
        is_even = page_number % 2 == 0
        outer_x = 14 if is_even else self.page_width - 14

        canvas.saveState()
        canvas.setStrokeColor(EDGE_COLOR)
        canvas.setLineWidth(0.4)
        canvas.line(outer_x, 36, outer_x, self.page_height - 36)

        canvas.setStrokeColor(ACCENT_COLOR)
        canvas.setLineWidth(0.3)
        if is_even:
            canvas.line(14, self.page_height - 28, 30, self.page_height - 28)
            canvas.line(14, 28, 28, 28)
        else:
            canvas.line(self.page_width - 14, self.page_height - 28, self.page_width - 30, self.page_height - 28)
            canvas.line(self.page_width - 14, 28, self.page_width - 28, 28)

        if page_number > 4 and not self._suppress_running_head and self._running_head:
            header_y = self.page_height - self.bleed - self.top_margin + 0.14 * inch
            sans_font = _font("KDPSans", "Helvetica")
            canvas.setStrokeColor(RULE_COLOR)
            canvas.setLineWidth(0.35)
            canvas.setFont(sans_font, 8)
            canvas.setFillColor(META_COLOR)

            if is_even:
                start_x = self.bleed + self.outside_margin
                canvas.line(start_x, header_y - 5, start_x + 72, header_y - 5)
                canvas.drawString(start_x, header_y, self._running_head[:48])
            else:
                canvas.line(self.page_width - self.outside_margin - 72, header_y - 5, self.page_width - self.outside_margin, header_y - 5)
                text = self._running_head[:48]
                text_width = stringWidth(text, sans_font, 8)
                canvas.drawString(self.page_width - self.outside_margin - text_width, header_y, text)

        if page_number > 2:
            sans_font = _font("KDPSans", "Helvetica")
            canvas.setFillColor(META_COLOR)
            canvas.setFont(sans_font, 9)
            canvas.drawCentredString(self.page_width / 2, self.bleed + self.bottom_margin - 0.18 * inch, str(page_number))

        canvas.restoreState()

    def _draw_page_finish(self, canvas, doc) -> None:  # type: ignore[no-untyped-def]
        page_number = canvas.getPageNumber()
        is_even = page_number % 2 == 0
        canvas.saveState()

        self._draw_outer_margin_art(canvas, is_even=is_even, page_kind=self._page_kind)
        self._draw_corner_accents(canvas, is_even=is_even, page_kind=self._page_kind)

        if self._page_kind == "section_divider":
            self._draw_divider_backdrop(canvas, is_even=is_even)
        elif self._page_kind == "title_page":
            self._draw_title_page_backdrop(canvas, is_even=is_even)

        canvas.restoreState()

    def _draw_outer_margin_art(self, canvas, *, is_even: bool, page_kind: str) -> None:
        outer_margin_width = self.outside_margin - 10
        if outer_margin_width <= 8:
            return

        x_anchor = self.bleed + (14 if is_even else self.page_width - self.outside_margin + 6)
        direction = 1 if is_even else -1
        start_y = self.page_height - 1.55 * inch
        height = 1.25 * inch if page_kind == "section_divider" else 0.95 * inch

        canvas.setStrokeColor(ORNAMENT_COLOR)
        canvas.setLineWidth(0.5)
        canvas.bezier(
            x_anchor,
            start_y,
            x_anchor + (direction * 8),
            start_y - 14,
            x_anchor + (direction * 3),
            start_y - (height / 2),
            x_anchor + (direction * 11),
            start_y - height,
        )
        canvas.bezier(
            x_anchor + (direction * 1),
            start_y - 28,
            x_anchor + (direction * 12),
            start_y - 36,
            x_anchor + (direction * 15),
            start_y - 20,
            x_anchor + (direction * 18),
            start_y - 32,
        )
        canvas.bezier(
            x_anchor + (direction * 5),
            start_y - 52,
            x_anchor + (direction * 16),
            start_y - 60,
            x_anchor + (direction * 14),
            start_y - 46,
            x_anchor + (direction * 21),
            start_y - 55,
        )

    def _draw_corner_accents(self, canvas, *, is_even: bool, page_kind: str) -> None:
        accent_x = self.bleed + 12 if is_even else self.page_width - 12
        direction = 1 if is_even else -1
        top_y = self.page_height - 34
        bottom_y = 34

        canvas.setStrokeColor(ACCENT_COLOR if page_kind == "section_divider" else ORNAMENT_COLOR)
        canvas.setLineWidth(0.35)
        canvas.line(accent_x, top_y, accent_x + (direction * 18), top_y - 6)
        canvas.line(accent_x + (direction * 4), top_y - 10, accent_x + (direction * 14), top_y - 20)
        canvas.line(accent_x, bottom_y, accent_x + (direction * 16), bottom_y + 7)
        canvas.line(accent_x + (direction * 3), bottom_y + 10, accent_x + (direction * 11), bottom_y + 22)

    def _draw_divider_backdrop(self, canvas, *, is_even: bool) -> None:
        center_x = self.page_width / 2
        divider_y = self.page_height / 2 + 0.18 * inch
        line_width = min(230, self.page_width * 0.42)

        canvas.setStrokeColor(ACCENT_COLOR)
        canvas.setLineWidth(0.7)
        canvas.line(center_x - line_width / 2, divider_y - 18, center_x + line_width / 2, divider_y - 18)
        canvas.setStrokeColor(ORNAMENT_COLOR)
        canvas.line(center_x - 34, divider_y + 40, center_x + 34, divider_y + 40)
        canvas.circle(center_x, divider_y + 40, 1.8, stroke=1, fill=0)

    def _draw_title_page_backdrop(self, canvas, *, is_even: bool) -> None:
        center_x = self.page_width / 2
        center_y = self.page_height / 2
        canvas.setStrokeColor(ORNAMENT_COLOR)
        canvas.setLineWidth(0.45)
        canvas.line(center_x - 54, center_y - 28, center_x + 54, center_y - 28)
        canvas.line(center_x - 32, center_y - 36, center_x + 32, center_y - 36)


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
            fontSize=24,
            leading=30,
            alignment=TA_CENTER,
            textColor=TEXT_COLOR,
            spaceAfter=12,
        ),
        "title_page_subtitle": ParagraphStyle(
            "TitlePageSubtitle",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=12.5,
            leading=19,
            alignment=TA_CENTER,
            textColor=META_COLOR,
            spaceAfter=16,
        ),
        "title_page_author": ParagraphStyle(
            "TitlePageAuthor",
            parent=sample["BodyText"],
            fontName=sans_bold,
            fontSize=11,
            leading=16,
            alignment=TA_CENTER,
            textColor=TEXT_COLOR,
            spaceAfter=10,
        ),
        "chapter_label": ParagraphStyle(
            "ChapterLabel",
            parent=sample["Heading1"],
            fontName=sans_bold,
            fontSize=10,
            leading=13,
            textColor=META_COLOR,
            spaceBefore=8,
            spaceAfter=4,
            uppercase=True,
        ),
        "chapter_title": ParagraphStyle(
            "ChapterTitle",
            parent=sample["Heading2"],
            fontName=title_font,
            fontSize=21,
            leading=26,
            textColor=TEXT_COLOR,
            spaceBefore=2,
            spaceAfter=8,
        ),
        "section": ParagraphStyle(
            "Section",
            parent=sample["Heading3"],
            fontName=sans_bold,
            fontSize=10.4,
            leading=14,
            textColor=TEXT_COLOR,
            spaceBefore=12,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=10.7,
            leading=15.8,
            textColor=TEXT_COLOR,
            spaceAfter=10.5,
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
            fontSize=10.2,
            leading=15.2,
            textColor=TEXT_COLOR,
            leftIndent=14,
            spaceAfter=2,
        ),
        "list_label": ParagraphStyle(
            "ListLabel",
            parent=sample["BodyText"],
            fontName=sans_bold,
            fontSize=9.3,
            leading=12,
            textColor=META_COLOR,
        ),
        "special_label": ParagraphStyle(
            "SpecialLabel",
            parent=sample["BodyText"],
            fontName=sans_bold,
            fontSize=9.2,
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
        "divider_quote": ParagraphStyle(
            "DividerQuote",
            parent=sample["BodyText"],
            fontName=body_font,
            fontSize=11.6,
            leading=18,
            alignment=TA_CENTER,
            textColor=META_COLOR,
            spaceAfter=10,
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


def _is_underscore_line(text: str) -> bool:
    return bool(text) and set(text) == {"_"}


def _build_dotted_line(prefix: str = "", line_width_ratio: float = 1.0) -> DottedWritingLine:
    return DottedWritingLine(prefix=prefix, line_width_ratio=line_width_ratio)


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
        story.append(SoftPanel(SpecialBlock(label, content, styles)))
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
    section_divider_mode = False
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
            story.append(PageKindMarker("content"))
            title_page_mode = False
            section_divider_mode = False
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
            section_divider_mode = False
            story.append(RunningHeadMarker("", suppress=True))
            story.append(PageKindMarker("title_page"))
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
            if stripped[2:] == "Section Divider":
                section_divider_mode = True
                story.append(PageKindMarker("section_divider"))
                story.append(RunningHeadMarker("", suppress=True))
            else:
                section_divider_mode = False
                story.append(PageKindMarker("content"))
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
            title_text = _normalize_inline(stripped[3:])
            if section_divider_mode:
                story.append(Spacer(1, 2.18 * inch))
                story.append(RunningHeadMarker("", suppress=True))
                story.append(Paragraph(title_text, styles["chapter_title"].clone("DividerTitle", alignment=TA_CENTER, spaceAfter=16)))
                story.append(PremiumDivider(width=168, centered=True, ornament=True))
                story.append(Spacer(1, 16))
            else:
                story.append(RunningHeadMarker(stripped[3:], suppress=True))
                story.append(Paragraph(title_text, styles["chapter_title"]))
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
            numbered_blank = re.match(r"^(\d+)\.\s+(_+)$", stripped)
            if numbered_blank:
                story.append(_build_dotted_line(prefix=f"{numbered_blank.group(1)}.", line_width_ratio=0.92))
                just_inserted_page_break = False
                index += 1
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
            checkbox_blank = re.match(r"^- \[ \]\s+(_+)$", stripped)
            if checkbox_blank:
                story.append(_build_dotted_line(prefix="[ ]", line_width_ratio=0.9))
                just_inserted_page_break = False
                index += 1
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
            target_style = styles["divider_quote"] if section_divider_mode else styles["center_meta"]
            story.append(Paragraph(_normalize_inline(stripped), target_style))
            just_inserted_page_break = False
            index += 1
            continue

        if special_label:
            special_content.append(stripped)
            just_inserted_page_break = False
            index += 1
            continue

        if _is_underscore_line(stripped):
            _flush_paragraph(paragraph_buffer, story, styles)
            story.append(_build_dotted_line())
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


def render_manuscript_pdf(
    markdown_text: str,
    output_path: str | Path,
    export_spec: ManuscriptExportSpec | None = None,
) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = ManuscriptDocTemplate(output_path, export_spec or ManuscriptExportSpec())
    story = _parse_markdown(markdown_text)
    if not story:
        raise ValueError("manuscript markdown must not be empty")

    doc.build(story)
    _strip_builtin_helvetica_resource(output_path)
    return output_path


def _strip_builtin_helvetica_resource(output_path: Path) -> None:
    reader = PdfReader(str(output_path))
    writer = PdfWriter()

    for page in reader.pages:
        cloned_page = page
        resources = cloned_page.get("/Resources")
        font_resources = resources.get("/Font").get_object() if resources and resources.get("/Font") else None
        helvetica_keys_to_strip: set[NameObject] = set()

        if font_resources:
            for font_key, font_ref in list(font_resources.items()):
                try:
                    font_obj = font_ref.get_object()
                except Exception:
                    continue
                if str(font_obj.get("/BaseFont")) == "/Helvetica":
                    helvetica_keys_to_strip.add(font_key)

        content_object = cloned_page.get_contents()
        if content_object is not None:
            content = ContentStream(content_object, reader)
            content.operations = [
                operation
                for operation in content.operations
                if not (
                    len(operation) == 2
                    and len(operation[0]) == 2
                    and operation[0][0] == NameObject("/F1")
                    and operation[1] == b"Tf"
                )
            ]

            new_stream = DecodedStreamObject()
            new_stream.set_data(content.flate_encode().get_data())
            cloned_page[NameObject("/Contents")] = writer._add_object(new_stream)

        if font_resources:
            for font_key in helvetica_keys_to_strip:
                if font_key in font_resources:
                    del font_resources[font_key]

        writer.add_page(cloned_page)

    with output_path.open("wb") as file_obj:
        writer.write(file_obj)

from __future__ import annotations

from app.core.schemas import PageSpec, QAReport


def get_revision_page_numbers(qa_report: QAReport) -> list[int]:
    return sorted({target.page_number for target in qa_report.revision_targets})


def get_pages_for_revision(pages: list[PageSpec], qa_report: QAReport) -> list[PageSpec]:
    revision_page_numbers = set(get_revision_page_numbers(qa_report))
    return [page for page in pages if page.page_number in revision_page_numbers]


def get_approved_pages(pages: list[PageSpec], qa_report: QAReport) -> list[PageSpec]:
    revision_page_numbers = set(get_revision_page_numbers(qa_report))
    return [page for page in pages if page.page_number not in revision_page_numbers]

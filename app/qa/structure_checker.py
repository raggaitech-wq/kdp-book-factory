from __future__ import annotations

from app.core.schemas import Blueprint, QACheckResult, QAIssue
from app.core.schemas import PageSpec


def run_structure_check(blueprint: Blueprint, pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []

    if len(pages) != blueprint.total_pages:
        issues.append(
            QAIssue(
                severity="critical",
                category="structure",
                message="Generated page count does not match blueprint total pages.",
            )
        )

    for expected_number, page in enumerate(pages, start=1):
        if page.page_number != expected_number:
            issues.append(
                QAIssue(
                    severity="high",
                    category="structure",
                    message="Page numbering is not sequential.",
                    page_number=page.page_number,
                )
            )

    for page in pages:
        if not page.blocks:
            issues.append(
                QAIssue(
                    severity="high",
                    category="structure",
                    message="Page has no content blocks.",
                    page_number=page.page_number,
                )
            )

    return QACheckResult(check_name="structure", passed=not issues, issues=issues)

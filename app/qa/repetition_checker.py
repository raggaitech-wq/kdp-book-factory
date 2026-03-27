from __future__ import annotations

from collections import defaultdict

from app.core.schemas import PageSpec, QACheckResult, QAIssue


def run_repetition_check(pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []
    seen_by_text: dict[str, list[int]] = defaultdict(list)

    for page in pages:
        for block in page.blocks:
            if block.prompt_label == "title":
                continue
            seen_by_text[block.text].append(page.page_number)

    for text, page_numbers in seen_by_text.items():
        if len(page_numbers) > 1:
            issues.append(
                QAIssue(
                    severity="medium",
                    category="repetition",
                    message=f"Exact prompt text is repeated on pages {page_numbers}.",
                    page_number=page_numbers[0],
                )
            )

    return QACheckResult(check_name="repetition", passed=not issues, issues=issues)

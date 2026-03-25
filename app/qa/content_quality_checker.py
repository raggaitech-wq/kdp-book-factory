from __future__ import annotations

from app.core.schemas import PageSpec, QACheckResult, QAIssue


def run_content_quality_check(pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []

    for page in pages:
        for block in page.blocks:
            text = block.text.strip()
            if len(text) < 20:
                issues.append(
                    QAIssue(
                        severity="medium",
                        category="content_quality",
                        message="Prompt text is too short to feel useful.",
                        page_number=page.page_number,
                        block_id=block.block_id,
                    )
                )
            if "lorem ipsum" in text.lower():
                issues.append(
                    QAIssue(
                        severity="high",
                        category="content_quality",
                        message="Placeholder text was found in the draft.",
                        page_number=page.page_number,
                        block_id=block.block_id,
                    )
                )

    return QACheckResult(check_name="content_quality", passed=not issues, issues=issues)

from __future__ import annotations

from app.core.schemas import PageSpec, QACheckResult, QAIssue


LOW_VALUE_FILLER_PHRASES = [
    "just try harder",
    "just focus",
    "be more productive",
    "stop procrastinating",
    "push through it",
]


def run_content_quality_check(pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []

    for page in pages:
        for block in page.blocks:
            text = block.text.strip()
            lowered = text.lower()

            if block.prompt_label != "title" and len(text) < 20:
                issues.append(
                    QAIssue(
                        severity="medium",
                        category="content_quality",
                        message="Prompt text is too short to feel useful.",
                        page_number=page.page_number,
                        block_id=block.block_id,
                    )
                )

            if "lorem ipsum" in lowered:
                issues.append(
                    QAIssue(
                        severity="high",
                        category="content_quality",
                        message="Placeholder text was found in the draft.",
                        page_number=page.page_number,
                        block_id=block.block_id,
                    )
                )

            for filler in LOW_VALUE_FILLER_PHRASES:
                if filler in lowered:
                    issues.append(
                        QAIssue(
                            severity="medium",
                            category="content_quality",
                            message=f"Low-value generic filler was found: '{filler}'.",
                            page_number=page.page_number,
                            block_id=block.block_id,
                        )
                    )
                    break

    return QACheckResult(check_name="content_quality", passed=not issues, issues=issues)

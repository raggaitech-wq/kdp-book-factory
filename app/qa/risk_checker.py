from __future__ import annotations

from app.core.schemas import PageSpec, QACheckResult, QAIssue


RISK_TERMS = [
    "diagnose",
    "diagnosis",
    "therapy",
    "therapeutic",
    "treatment",
    "cure",
    "guarantee",
    "medical advice",
    "clinical",
    "prescription",
    "medication",
]


def run_risk_check(pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []

    for page in pages:
        for block in page.blocks:
            lowered = block.text.lower()
            for term in RISK_TERMS:
                if term in lowered:
                    issues.append(
                        QAIssue(
                            severity="high",
                            category="risk",
                            message=f"Potentially risky language found: '{term}'.",
                            page_number=page.page_number,
                            block_id=block.block_id,
                        )
                    )
                    break

    return QACheckResult(check_name="risk", passed=not issues, issues=issues)

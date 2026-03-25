from __future__ import annotations

from app.core.schemas import Blueprint, PageSpec, QAReport, QARevisionTarget
from app.qa.content_quality_checker import run_content_quality_check
from app.qa.repetition_checker import run_repetition_check
from app.qa.risk_checker import run_risk_check
from app.qa.structure_checker import run_structure_check
from app.qa.template_integrity_checker import run_template_integrity_check


PENALTY_BY_SEVERITY = {
    "low": 2,
    "medium": 5,
    "high": 10,
    "critical": 20,
}


def _build_revision_targets(report_checks) -> list[QARevisionTarget]:
    targets_by_page: dict[int, QARevisionTarget] = {}

    for check in report_checks:
        for issue in check.issues:
            if issue.page_number is None:
                continue
            priority = "high" if issue.severity in {"high", "critical"} else "medium"
            if issue.page_number not in targets_by_page:
                targets_by_page[issue.page_number] = QARevisionTarget(
                    page_number=issue.page_number,
                    reason=issue.message,
                    priority=priority,
                )

    return [targets_by_page[page_number] for page_number in sorted(targets_by_page)]


def _score_checks(report_checks) -> int:
    penalty = 0
    for check in report_checks:
        for issue in check.issues:
            penalty += PENALTY_BY_SEVERITY[issue.severity]
    return max(0, 100 - penalty)


def run_qa(project_name: str, blueprint: Blueprint, pages: list[PageSpec]) -> QAReport:
    checks = [
        run_structure_check(blueprint, pages),
        run_repetition_check(pages),
        run_content_quality_check(pages),
        run_template_integrity_check(blueprint, pages),
        run_risk_check(pages),
    ]
    score = _score_checks(checks)
    revision_targets = _build_revision_targets(checks)

    if any(issue.severity == "critical" for check in checks for issue in check.issues):
        overall_status = "failed"
    elif revision_targets:
        overall_status = "needs_revision"
    else:
        overall_status = "passed"

    summary = (
        f"QA completed with score {score}/100. "
        f"Found {sum(len(check.issues) for check in checks)} issues across {len(checks)} checks."
    )

    return QAReport(
        project_name=project_name,
        score=score,
        overall_status=overall_status,
        checks=checks,
        revision_targets=revision_targets,
        summary=summary,
    )

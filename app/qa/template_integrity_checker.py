from __future__ import annotations

from app.core.schemas import Blueprint, PageSpec, QACheckResult, QAIssue


def run_template_integrity_check(blueprint: Blueprint, pages: list[PageSpec]) -> QACheckResult:
    issues: list[QAIssue] = []
    template_map = {template.template_id: template for template in blueprint.page_templates}
    section_map = {section.title: section for section in blueprint.sections}

    for page in pages:
        section = section_map.get(page.section_title)
        template = template_map.get(page.template_id)

        if section is None:
            issues.append(
                QAIssue(
                    severity="high",
                    category="template_integrity",
                    message="Page refers to an unknown section.",
                    page_number=page.page_number,
                )
            )
            continue

        if template is None:
            issues.append(
                QAIssue(
                    severity="critical",
                    category="template_integrity",
                    message="Page refers to an unknown template.",
                    page_number=page.page_number,
                )
            )
            continue

        if page.template_id not in section.page_template_ids:
            issues.append(
                QAIssue(
                    severity="high",
                    category="template_integrity",
                    message="Page template is not allowed for its section.",
                    page_number=page.page_number,
                )
            )

        if len(page.blocks) != len(template.prompt_slots):
            issues.append(
                QAIssue(
                    severity="medium",
                    category="template_integrity",
                    message="Page block count does not match template slot count.",
                    page_number=page.page_number,
                )
            )

    return QACheckResult(check_name="template_integrity", passed=not issues, issues=issues)

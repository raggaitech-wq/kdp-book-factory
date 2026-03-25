from __future__ import annotations

from app.book_profiles import get_book_profile
from app.core.schemas import BookBrief, Blueprint, BlueprintSection, PageTemplateSpec
from app.data.template_specs import TEMPLATE_SPECS


def generate_blueprint(book_brief: BookBrief) -> Blueprint:
    profile = get_book_profile(book_brief)
    sections = [BlueprintSection(**section) for section in profile.section_layout]
    page_templates = [
        PageTemplateSpec(
            template_id=template_id,
            template_name=str(TEMPLATE_SPECS[template_id]["template_name"]),
            layout_type=str(TEMPLATE_SPECS[template_id]["layout_type"]),
            prompt_slots=list(TEMPLATE_SPECS[template_id]["slot_order"]),
            instructions=str(TEMPLATE_SPECS[template_id]["instructions"]),
        )
        for template_id in profile.allowed_template_ids
    ]
    generation_rules = {
        "profile_id": profile.profile_id,
        "tone": book_brief.tone,
        "audience": book_brief.audience,
        "content_level": book_brief.content_level,
        "trim_size": book_brief.trim_size,
        "interior_style": book_brief.interior_style,
        "qa_notes": profile.qa_notes,
        **profile.generation_rules,
    }
    total_pages = sum(section.page_count for section in sections)

    return Blueprint(
        project_name=book_brief.project_name,
        sections=sections,
        page_templates=page_templates,
        generation_rules=generation_rules,
        total_pages=total_pages,
    )

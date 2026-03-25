from __future__ import annotations

from app.book_profiles import get_book_profile
from app.core.schemas import Blueprint, BookBrief, ContentBlock, PageSpec
from app.data.prompt_families import PROMPT_FAMILIES
from app.data.template_specs import TEMPLATE_SPECS


def _build_template_lookup(blueprint: Blueprint) -> dict[str, object]:
    return {template.template_id: template for template in blueprint.page_templates}


def _select_prompt(
    family_name: str,
    page_number: int,
    slot_index: int,
    used_prompts: set[str],
    section_title: str,
) -> str:
    if family_name == "__section_title__":
        return f"{section_title} {page_number}"
    if family_name == "__blank_lines__":
        return f"Use the writing lines below to capture notes, planning details, or next steps for page {page_number}."
    if family_name == "__checkbox_group__":
        return f"Use the checkbox area to track your routine support items for page {page_number}."

    prompt_options = PROMPT_FAMILIES[family_name]
    base_index = (page_number + slot_index - 1) % len(prompt_options)

    for offset in range(len(prompt_options)):
        candidate = prompt_options[(base_index + offset) % len(prompt_options)]
        if candidate not in used_prompts:
            used_prompts.add(candidate)
            return candidate

    fallback = f"{prompt_options[base_index]} (variation {page_number}-{slot_index})"
    used_prompts.add(fallback)
    return fallback


def generate_pages(book_brief: BookBrief, blueprint: Blueprint) -> list[PageSpec]:
    profile = get_book_profile(book_brief)
    template_lookup = _build_template_lookup(blueprint)
    used_prompts: set[str] = set()
    pages: list[PageSpec] = []
    page_number = 1

    for section in blueprint.sections:
        for section_page_index in range(section.page_count):
            template_id = section.page_template_ids[
                section_page_index % len(section.page_template_ids)
            ]
            template = template_lookup[template_id]
            template_spec = TEMPLATE_SPECS[template_id]
            family_map = profile.prompt_family_map[template_id]
            slot_order = list(template_spec["slot_order"])
            block_type = str(template_spec["block_type"])

            blocks = [
                ContentBlock(
                    block_id=f"page-{page_number}-block-{slot_index + 1}",
                    block_type=block_type,
                    text=_select_prompt(
                        family_name=family_map[slot_name],
                        page_number=page_number,
                        slot_index=slot_index + 1,
                        used_prompts=used_prompts,
                        section_title=section.title,
                    ),
                    prompt_label=slot_name,
                )
                for slot_index, slot_name in enumerate(slot_order)
            ]

            pages.append(
                PageSpec(
                    page_number=page_number,
                    section_title=section.title,
                    template_id=template.template_id,
                    blocks=blocks,
                )
            )
            page_number += 1

    if len(pages) != blueprint.total_pages:
        raise ValueError("Generated page count does not match blueprint total_pages")

    return pages


def generate_content(book_brief: BookBrief, blueprint: Blueprint) -> list[PageSpec]:
    return generate_pages(book_brief=book_brief, blueprint=blueprint)

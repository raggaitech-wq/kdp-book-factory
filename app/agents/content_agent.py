from __future__ import annotations

from app.book_profiles import get_book_profile
from app.core.schemas import Blueprint, BookBrief, ContentBlock, PageSpec
from app.data.prompt_families import PROMPT_FAMILIES
from app.data.template_specs import TEMPLATE_SPECS


def _build_template_lookup(blueprint: Blueprint) -> dict[str, object]:
    return {template.template_id: template for template in blueprint.page_templates}


SHORT_FALLBACK_SUFFIXES = [
    "for today",
    "right now",
    "this week",
    "with honesty",
    "with clarity",
    "with patience",
    "with gentleness",
    "in this season",
    "without rushing",
    "more truthfully",
]

SKETCH_BOX_PROMPTS = [
    "Sketch the room, shelf, drawer, or routine flow here. Keep it rough. Circle the zone that creates the most friction and mark one calmer arrangement.",
    "Use this box to map the space as it is now, then label the one area that needs a simpler job.",
    "Draw a rough version of the room and mark where clutter starts, where it spreads, and where you want relief first.",
    "Sketch the layout and underline the surface, corner, or drop zone that keeps collecting unfinished decisions.",
    "Map the room simply and mark what should stay visible, what should be stored, and what should leave entirely.",
    "Use this sketch box to test a calmer setup before you move anything in real life.",
    "Draw the room and mark the path you move through most often. Where is the clutter interrupting that flow?",
    "Sketch the current setup and circle the one zone that could become your visible win.",
    "Map the space and label what belongs near the point of use instead of wandering through the room.",
    "Draw a rough floor plan and mark where visual noise is highest versus where calm could begin.",
    "Use this box to sketch a before-and-after version of the area in the simplest possible shapes.",
    "Map the space and label what should stay open, what should be grouped, and what needs a clearer home.",
    "Sketch the room and note where your routine gets delayed by objects, piles, or missing systems.",
    "Use this area to draw the setup that would make the room easier to reset in under five minutes.",
    "Map the clutter hotspot and mark one boundary that would keep it from spreading again.",
    "Sketch the space as honestly as it feels, then circle the easiest zone to simplify first.",
    "Draw the room and label the storage, traffic flow, and surfaces that need less decision-making.",
    "Use this page to sketch a calmer layout that supports how you actually live, not an ideal version of the room.",
]

SKETCH_BOX_SUFFIXES = [
    "Start with the zone that would create the fastest relief.",
    "Keep the sketch practical rather than pretty.",
    "Mark the one change that would make the space easier to maintain.",
    "Circle the area that should feel calm first.",
    "Label what stays visible and what can be tucked away.",
    "Keep the plan simple enough to act on this week.",
    "Underline the part of the room that interrupts flow most often.",
    "Mark one system that would reduce repeat clutter here.",
    "Show the version of the space that supports real daily use.",
    "Note the easiest visible win before you leave the page.",
]


def _journal_write_space_prompt(section_title: str, page_number: int) -> str:
    section_key = section_title.lower()
    openers = [
        "Use this space to stay with the real details.",
        "Write this in the most honest way you can.",
        "Let this space hold the version of the story that feels true.",
        "Use this page to go one layer deeper than your first answer.",
        "Write without polishing the feeling into something neater.",
        "Stay with what actually happened, not only what you made it mean.",
        "Let the details be specific enough that you recognize yourself in them.",
        "Write the part you almost decided to skip.",
        "Use this page to tell the truth in plain language.",
    ]
    anchors = [
        "Begin with the moment that still feels charged.",
        "Name the detail your mind keeps returning to.",
        "Start with what felt off, tender, relieving, or unexpectedly clear.",
        "Follow the moment that carried the most emotional weight.",
        "Write toward the part that still feels unfinished in you.",
        "Start where your body remembers the moment most clearly.",
        "Begin with what changed your energy, even if it seemed small.",
    ]
    modifiers = [
        "Let the page move slower than your usual self-editing.",
        "Try not to rush to the lesson before you have named the experience.",
        "Keep one concrete detail in the paragraph so the reflection stays real.",
        "Write as if you are clarifying the moment for yourself, not defending it.",
        "Stay close to what was said, felt, avoided, or needed.",
        "Let honesty matter more than sounding composed.",
    ]
    closers_by_section = {
        "gratitude": [
            "Include the small detail that made gratitude feel real rather than automatic.",
            "Focus on the ordinary thing that quietly made the day better.",
            "Notice what supported you in a way that could have gone unthanked.",
            "Write the moment of goodness as specifically as you can remember it.",
            "Let appreciation sound concrete, not ceremonial.",
        ],
        "emotional": [
            "Name what you felt, what you needed, and what you may not have said out loud.",
            "Write what the feeling seemed to protect, interrupt, or ask for.",
            "Describe the emotional shift without judging it too quickly.",
            "Let the page hold the feeling before you rush to solve it.",
            "Stay with the feeling long enough to understand what it was reacting to.",
        ],
        "goal": [
            "Name the friction, the next step, and the support that would make follow-through more realistic.",
            "Write the goal in a way that fits your real life, not your idealized version of it.",
            "Be honest about what feels meaningful, heavy, or hard to sustain.",
            "Turn insight into one concrete move you could actually make.",
            "Clarify what matters enough to act on, not just admire from a distance.",
        ],
        "weekly": [
            "Notice what drained you, what steadied you, and what deserves to change next week.",
            "Write the week as it was lived, not as it looked from the outside.",
            "Name what you want to keep, release, and simplify before the next week begins.",
            "Let the page catch the lesson before the pace of life hides it again.",
            "Make room for what the week cost you as well as what it taught you.",
        ],
        "default": [
            "Follow the thought, feeling, or pattern that feels most alive.",
            "Stay with the truth that feels quieter but more important.",
            "Write toward clarity, not performance.",
            "Let the page reveal what your first response did not.",
            "Let the reflection become specific enough to teach you something.",
        ],
    }

    if "gratitude" in section_key:
        closers = closers_by_section["gratitude"]
    elif "emotional" in section_key:
        closers = closers_by_section["emotional"]
    elif "goal" in section_key:
        closers = closers_by_section["goal"]
    elif "weekly" in section_key:
        closers = closers_by_section["weekly"]
    else:
        closers = closers_by_section["default"]

    opener = openers[(page_number - 1) % len(openers)]
    anchor = anchors[((page_number * 2) - 1) % len(anchors)]
    modifier = modifiers[((page_number * 5) - 1) % len(modifiers)]
    closer = closers[((page_number * 3) - 1) % len(closers)]
    return f"{opener} {anchor} {modifier} {closer}"


def _declutter_write_space_prompt(section_title: str, page_number: int) -> str:
    section_key = section_title.lower()
    openers = [
        "Use this space to turn visual overwhelm into a smaller, clearer plan.",
        "Write the practical version of the reset, not the perfect one.",
        "Use this page to make the next visible step easier to act on.",
        "Write what the room, routine, or habit is actually asking for.",
        "Keep the plan simple enough that you could begin before your energy drops.",
        "Use this page to replace background stress with one concrete action.",
    ]
    anchors = [
        "Start with the surface, zone, or decision that keeps pulling your attention first.",
        "Begin with the point of friction that repeats most often in this space.",
        "Name what feels loud, what feels heavy, and what would create relief fastest.",
        "Start with what would make the room easier to use tonight, not just prettier later.",
        "Describe the smallest reset that would change the feel of the space.",
        "Begin with what your eyes and nervous system both keep reacting to.",
    ]
    closers_by_section = {
        "audit": [
            "Notice what the clutter costs you in attention, time, or energy before naming the fix.",
            "Stay specific about what keeps repeating instead of writing a vague wish for change.",
            "Write the real friction point so the plan addresses what is actually happening.",
        ],
        "room": [
            "Name what belongs here, what does not, and what needs a simpler home.",
            "Focus on function before aesthetics so the reset lasts longer than a weekend.",
            "Write the version of the room that would support your routine with less effort.",
        ],
        "maintenance": [
            "Keep the reset light enough that you could repeat it next week without resistance.",
            "Choose a maintenance step that protects relief instead of creating another standard to fail.",
            "Write the weekly rhythm that would keep this area from quietly rebuilding.",
        ],
        "default": [
            "End with one practical move you can finish or schedule with confidence.",
            "Let the page move you toward clarity, not a bigger list.",
            "Turn the insight into something visible, doable, and easy to remember.",
        ],
    }

    if "audit" in section_key:
        closers = closers_by_section["audit"]
    elif "room" in section_key or "clarity" in section_key:
        closers = closers_by_section["room"]
    elif "maintenance" in section_key or "weekly" in section_key:
        closers = closers_by_section["maintenance"]
    else:
        closers = closers_by_section["default"]

    opener = openers[(page_number - 1) % len(openers)]
    anchor = anchors[((page_number * 2) - 1) % len(anchors)]
    closer = closers[((page_number * 3) - 1) % len(closers)]
    return f"{opener} {anchor} {closer}"


def _select_prompt(
    family_name: str,
    page_number: int,
    slot_index: int,
    slot_name: str,
    template_id: str,
    used_prompts: set[str],
    section_title: str,
) -> str:
    if family_name == "__section_title__":
        return f"{section_title} {page_number}"
    if family_name == "__blank_lines__":
        section_key = section_title.lower()
        if slot_name in {"free_write", "writing_lines"}:
            if any(
                marker in section_key
                for marker in ["gratitude", "emotional", "goal", "weekly", "daily self-reflection", "journal guide"]
            ):
                return _journal_write_space_prompt(section_title, page_number)
            if any(
                marker in section_key
                for marker in ["declutter", "reset", "clarity", "maintenance", "audit", "room", "habit", "orientation"]
            ):
                return _declutter_write_space_prompt(section_title, page_number)
        return f"Use the writing lines below to capture notes, planning details, or next steps for page {page_number}."
    if family_name == "__checkbox_group__":
        return f"Use the checkbox area to track your routine support items for page {page_number}."
    if family_name == "__sketch_box__":
        base = SKETCH_BOX_PROMPTS[(page_number - 1) % len(SKETCH_BOX_PROMPTS)]
        suffix = SKETCH_BOX_SUFFIXES[((page_number * 3) - 1) % len(SKETCH_BOX_SUFFIXES)]
        return f"{base} {suffix}"

    prompt_options = PROMPT_FAMILIES[family_name]
    base_index = (page_number + slot_index - 1) % len(prompt_options)

    if slot_name == "title":
        return prompt_options[base_index]

    for offset in range(len(prompt_options)):
        candidate = prompt_options[(base_index + offset) % len(prompt_options)]
        if candidate not in used_prompts:
            used_prompts.add(candidate)
            return candidate

    base_prompt = prompt_options[base_index].rstrip()
    prompt_is_question = base_prompt.endswith("?")
    base_prompt = base_prompt.rstrip("? .")
    for suffix in SHORT_FALLBACK_SUFFIXES:
        if prompt_is_question:
            candidate = f"{base_prompt} {suffix}?"
        else:
            candidate = f"{base_prompt} {suffix}."
        if candidate not in used_prompts:
            used_prompts.add(candidate)
            return candidate

    if prompt_is_question:
        candidate = f"{base_prompt} on page {page_number}?"
    else:
        candidate = f"{base_prompt} on page {page_number}."
    used_prompts.add(candidate)
    return candidate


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
            section_overrides = profile.section_slot_prompt_families.get(section.title, {})

            blocks = [
                ContentBlock(
                    block_id=f"page-{page_number}-block-{slot_index + 1}",
                    block_type=block_type,
                    text=_select_prompt(
                        family_name=section_overrides.get(slot_name, family_map[slot_name]),
                        page_number=page_number,
                        slot_index=slot_index + 1,
                        slot_name=slot_name,
                        template_id=template_id,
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

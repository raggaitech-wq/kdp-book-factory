from __future__ import annotations

from app.book_profiles import BookProfile


SELF_REFLECTION_JOURNAL_PROFILE = BookProfile(
    profile_id="self_reflection_journal",
    display_name="Self Reflection Journal",
    match_terms=("self-reflection", "self reflection", "journal"),
    section_layout=[
        {
            "title": "Introduction and Journal Guide",
            "purpose": "Orient the reader and explain how to use the journal consistently.",
            "page_count": 4,
            "page_template_ids": ["intro_instruction", "values_focus"],
            "notes": "Keep setup pages concise and practical.",
        },
        {
            "title": "Daily Self-Reflection",
            "purpose": "Build a repeatable daily habit with guided prompts and writing space.",
            "page_count": 54,
            "page_template_ids": ["daily_reflection"],
            "notes": "This is the core section and should provide most of the writing pages.",
        },
        {
            "title": "Gratitude Practice",
            "purpose": "Encourage positive reflection through short gratitude exercises.",
            "page_count": 12,
            "page_template_ids": ["gratitude_log"],
            "notes": "Use simple prompts with generous blank space.",
        },
        {
            "title": "Goal Clarity and Intention Setting",
            "purpose": "Help the reader define priorities, goals, and next actions.",
            "page_count": 10,
            "page_template_ids": ["goal_clarity"],
            "notes": "Blend guided prompts with short planning fields.",
        },
        {
            "title": "Emotional Awareness Check-Ins",
            "purpose": "Support emotional naming, pattern recognition, and gentle self-observation.",
            "page_count": 10,
            "page_template_ids": ["emotion_check_in"],
            "notes": "Keep language calm and non-clinical.",
        },
        {
            "title": "Weekly Reflection and Reset",
            "purpose": "Provide a weekly structure for reviewing progress and resetting intentions.",
            "page_count": 10,
            "page_template_ids": ["weekly_reset"],
            "notes": "Use recap and reset prompts with room for action planning.",
        },
    ],
    allowed_template_ids=[
        "intro_instruction",
        "values_focus",
        "daily_reflection",
        "gratitude_log",
        "goal_clarity",
        "emotion_check_in",
        "weekly_reset",
    ],
    prompt_family_map={
        "intro_instruction": {
            "welcome_message": "journal_welcome_message",
            "how_to_use": "journal_how_to_use",
            "encouragement": "journal_encouragement",
        },
        "values_focus": {
            "core_values": "journal_core_values",
            "current_focus": "journal_current_focus",
            "intention": "journal_intention",
        },
        "daily_reflection": {
            "prompt_1": "journal_daily_prompt_1",
            "prompt_2": "journal_daily_prompt_2",
            "prompt_3": "journal_daily_prompt_3",
            "free_write": "journal_free_write",
        },
        "gratitude_log": {
            "gratitude_1": "journal_gratitude_1",
            "gratitude_2": "journal_gratitude_2",
            "gratitude_3": "journal_gratitude_3",
            "reflection_note": "journal_gratitude_reflection",
        },
        "goal_clarity": {
            "priority_goal": "journal_priority_goal",
            "why_it_matters": "journal_why_it_matters",
            "next_step": "journal_next_step",
            "obstacles": "journal_obstacles",
        },
        "emotion_check_in": {
            "current_emotion": "journal_current_emotion",
            "trigger": "journal_trigger",
            "body_signal": "journal_body_signal",
            "gentle_response": "journal_gentle_response",
        },
        "weekly_reset": {
            "week_summary": "journal_week_summary",
            "lesson_learned": "journal_lesson_learned",
            "release": "journal_release",
            "next_focus": "journal_next_focus",
        },
    },
    metadata_defaults={
        "title": "Self-Reflection Journal",
        "subtitle": "A guided journal for clarity, emotional awareness, and personal growth",
        "short_description": "A practical guided journal for steady self-reflection and personal insight.",
        "long_description": (
            "A guided self-reflection journal with thoughtful prompts, writing space, and "
            "weekly reset pages designed to help adults build a steady reflection habit."
        ),
        "keywords": [
            "self-reflection journal",
            "guided journal",
            "personal growth",
            "emotional awareness",
            "weekly reflection",
            "gratitude journal",
            "mindfulness prompts",
        ],
        "category_suggestions": [
            "Self-Help / Journaling",
            "Self-Help / Personal Growth / Success",
        ],
        "author_name": "KDP Book Factory",
    },
    qa_notes=[
        "Avoid therapeutic claims.",
        "Keep tone calm and encouraging.",
        "Prefer reflective questions over prescriptive instructions.",
    ],
    generation_rules={
        "writing_space": "generous",
        "prompt_style": "short, practical, and supportive",
        "avoid": [
            "medical or therapeutic claims",
            "copyrighted quotations",
            "dense paragraphs",
            "judgmental language",
        ],
        "consistency_rules": [
            "Keep each prompt page visually uncluttered.",
            "Use black-and-white friendly layouts only.",
            "Prefer reflection prompts over instructional text after the introduction.",
            "Ensure each template can be reused across multiple pages.",
        ],
    },
)

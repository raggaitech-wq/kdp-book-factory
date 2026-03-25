from __future__ import annotations

from app.book_profiles import BookProfile


ADHD_PLANNER_PROFILE = BookProfile(
    profile_id="adhd_planner",
    display_name="ADHD Daily Planner for Adults",
    match_terms=("adhd", "planner", "focus"),
    section_layout=[
        {
            "title": "How to Use This Planner",
            "purpose": "Introduce the planner in a supportive, non-clinical, easy-to-use way.",
            "page_count": 4,
            "page_template_ids": ["planner_intro_page"],
            "notes": "Keep setup pages practical and calming.",
        },
        {
            "title": "Daily Priority Planning",
            "purpose": "Help the reader choose a manageable set of daily priorities.",
            "page_count": 36,
            "page_template_ids": ["daily_priority_page", "energy_checkin_page"],
            "notes": "Focus on clarity, simplicity, and reduced overwhelm.",
        },
        {
            "title": "Brain Dump",
            "purpose": "Create a low-pressure space to unload thoughts and tasks.",
            "page_count": 14,
            "page_template_ids": ["brain_dump_page"],
            "notes": "Encourage task capture before prioritization.",
        },
        {
            "title": "Focus Sessions",
            "purpose": "Support short focus blocks with clear goals and distraction planning.",
            "page_count": 14,
            "page_template_ids": ["focus_block_page"],
            "notes": "Keep prompts short and easy to act on.",
        },
        {
            "title": "Task Breakdown",
            "purpose": "Break large tasks into smaller and more approachable steps.",
            "page_count": 14,
            "page_template_ids": ["task_breakdown_page"],
            "notes": "Avoid shame-based productivity language.",
        },
        {
            "title": "Routine Support",
            "purpose": "Encourage routines that reduce friction and improve daily structure.",
            "page_count": 14,
            "page_template_ids": ["routine_tracker_page", "energy_checkin_page"],
            "notes": "Treat routines as support tools rather than rigid rules.",
        },
        {
            "title": "Weekly Review and Reset",
            "purpose": "Review progress, notice patterns, and prepare for a simpler next week.",
            "page_count": 14,
            "page_template_ids": ["weekly_reset_page"],
            "notes": "Use practical, supportive prompts without clinical framing.",
        },
    ],
    allowed_template_ids=[
        "planner_intro_page",
        "daily_priority_page",
        "brain_dump_page",
        "focus_block_page",
        "task_breakdown_page",
        "routine_tracker_page",
        "energy_checkin_page",
        "weekly_reset_page",
    ],
    prompt_family_map={
        "planner_intro_page": {
            "title": "__section_title__",
            "welcome_message": "overwhelm_reduction",
            "how_to_use": "routine_building",
            "support_prompt": "focus",
        },
        "daily_priority_page": {
            "title": "__section_title__",
            "top_3_priorities": "focus",
            "must_do_task": "task_breakdown",
            "notes_section": "overwhelm_reduction",
        },
        "brain_dump_page": {
            "title": "__section_title__",
            "prompt_question": "overwhelm_reduction",
            "writing_lines": "__blank_lines__",
        },
        "focus_block_page": {
            "title": "__section_title__",
            "focus_goal": "focus",
            "distraction_list": "distraction_management",
            "time_block": "focus",
            "notes_section": "__blank_lines__",
        },
        "task_breakdown_page": {
            "title": "__section_title__",
            "big_task": "task_breakdown",
            "smaller_steps": "task_breakdown",
            "first_action": "task_breakdown",
            "notes_section": "__blank_lines__",
        },
        "routine_tracker_page": {
            "title": "__section_title__",
            "routine_list": "routine_building",
            "checkbox_group": "__checkbox_group__",
            "notes_section": "__blank_lines__",
        },
        "energy_checkin_page": {
            "title": "__section_title__",
            "energy_scale": "energy_checkin",
            "support_prompt": "overwhelm_reduction",
            "notes_section": "__blank_lines__",
        },
        "weekly_reset_page": {
            "title": "__section_title__",
            "wins": "weekly_reset",
            "challenges": "weekly_reset",
            "adjustments": "weekly_reset",
            "next_week_focus": "weekly_reset",
        },
    },
    metadata_defaults={
        "title": "ADHD Daily Planner for Adults",
        "subtitle": "A Guided Planning Workbook for Focus, Task Breakdown, and Weekly Reset",
        "short_description": "A practical daily planner designed to help adults with ADHD simplify planning and reduce overwhelm.",
        "long_description": (
            "A supportive daily planner for adults with ADHD who want clearer priorities, "
            "better task breakdown, more workable routines, and calmer weekly resets. "
            "This guided planner focuses on practical organization, focus support, and "
            "easy-to-use planning pages without exaggerated promises or clinical framing."
        ),
        "keywords": [
            "adhd daily planner for adults",
            "adhd planner workbook",
            "focus planner for adults",
            "task breakdown planner",
            "overwhelm reduction planner",
            "routine support planner",
            "weekly reset workbook",
        ],
        "category_suggestions": [
            "Self-Help / Time Management",
            "Self-Help / Personal Growth / Success",
        ],
        "author_name": "KDP Book Factory",
    },
    qa_notes=[
        "Avoid diagnosis, treatment, or cure language.",
        "Prefer practical planning support over clinical framing.",
        "Flag filler advice that sounds generic or shaming.",
    ],
    generation_rules={
        "writing_space": "structured_and_generous",
        "prompt_style": "supportive, practical, clear, encouraging",
        "avoid": [
            "medical claims",
            "diagnosis language",
            "treatment language",
            "cure language",
            "clinical promises",
            "shame-based productivity language",
        ],
        "consistency_rules": [
            "Keep layouts clean and black-and-white friendly.",
            "Use short prompts and structured sections.",
            "Focus on clarity, overwhelm reduction, and task breakdown.",
            "Support routines without sounding rigid or clinical.",
        ],
    },
)

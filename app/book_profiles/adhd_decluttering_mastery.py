from __future__ import annotations

from app.book_profiles import BookProfile


ADHD_DECLUTTERING_MASTERY_PROFILE = BookProfile(
    profile_id="adhd_decluttering_mastery",
    display_name="ADHD Decluttering Mastery",
    match_terms=(
        "adhd-decluttering",
        "adhd decluttering",
        "adhd friendly home decluttering",
        "adhd clutter",
        "adhd organizing",
    ),
    section_layout=[
        {
            "title": "Why Clutter Hits Harder With ADHD",
            "purpose": "Explain why traditional decluttering advice breaks down for ADHD adults and replace shame with workable understanding.",
            "page_count": 12,
            "page_template_ids": ["guide_explainer_page", "declutter_case_study_page", "how_to_use"],
            "notes": "Keep the opening validating, practical, and non-clinical.",
        },
        {
            "title": "Micro Steps for Overwhelm and Task Paralysis",
            "purpose": "Teach how to start when energy, focus, or emotional bandwidth is low.",
            "page_count": 12,
            "page_template_ids": ["guide_explainer_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "Build momentum with tiny finishes rather than perfect plans.",
        },
        {
            "title": "Body Doubling, Visual Cues, and Getting Going",
            "purpose": "Show how external structure can help ADHD adults begin and continue decluttering work.",
            "page_count": 12,
            "page_template_ids": ["guide_explainer_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "Focus on visible cues, setup friction, and simple support tools.",
        },
        {
            "title": "Room by Room: Bedroom, Kitchen, and Entryway",
            "purpose": "Solve the most common ADHD clutter hotspots with room-specific systems.",
            "page_count": 18,
            "page_template_ids": ["room_strategy_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "Use concrete room problems and calmer setup ideas instead of generic organizing advice.",
        },
        {
            "title": "Room by Room: Living Spaces, Paper, and Hidden Clutter",
            "purpose": "Address doom piles, paper backlogs, catch-all rooms, and organized-looking clutter that still creates stress.",
            "page_count": 16,
            "page_template_ids": ["room_strategy_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "Teach visible wins, paper flow, and less draining storage rules.",
        },
        {
            "title": "Reset Rituals When Systems Break Down",
            "purpose": "Give the reader a way to recover when routines collapse and clutter starts building again.",
            "page_count": 14,
            "page_template_ids": ["guide_explainer_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "Keep the language compassionate and restart-focused.",
        },
        {
            "title": "Support Scripts, Maintenance, and a Home You Can Trust",
            "purpose": "Help the reader maintain progress, ask for support, and create a home that feels calmer without chasing perfection.",
            "page_count": 16,
            "page_template_ids": ["guide_explainer_page", "declutter_case_study_page", "declutter_reset_blueprint_page"],
            "notes": "End with realistic maintenance, communication, and pride in progress.",
        },
    ],
    allowed_template_ids=[
        "guide_explainer_page",
        "how_to_use",
        "room_strategy_page",
        "declutter_reset_blueprint_page",
        "declutter_case_study_page",
    ],
    prompt_family_map={
        "guide_explainer_page": {
            "title": "adhd_declutter_guide_titles",
            "core_idea": "adhd_declutter_foundation_core_idea",
            "why_it_matters": "adhd_declutter_foundation_why",
            "modern_shift": "adhd_declutter_foundation_shift",
        },
        "how_to_use": {
            "title": "adhd_declutter_how_to_use_titles",
            "how_to_use_guidance": "adhd_declutter_how_to_use_guidance",
            "gentle_reminder": "adhd_declutter_how_to_use_reminder",
        },
        "room_strategy_page": {
            "title": "adhd_declutter_strategy_titles",
            "common_problem": "adhd_declutter_foundation_problem",
            "what_to_change": "adhd_declutter_foundation_change",
            "modern_solution": "adhd_declutter_foundation_solution",
            "implementation_tip": "adhd_declutter_foundation_tip",
        },
        "declutter_reset_blueprint_page": {
            "title": "adhd_declutter_blueprint_titles",
            "focus_zone": "adhd_declutter_foundation_focus_zone",
            "three_step_reset": "adhd_declutter_foundation_three_step_reset",
            "maintenance_rule": "adhd_declutter_foundation_maintenance_rule",
            "notes_section": "__blank_lines__",
        },
        "declutter_case_study_page": {
            "title": "adhd_declutter_case_titles",
            "before_pattern": "adhd_declutter_foundation_before_pattern",
            "after_pattern": "adhd_declutter_foundation_after_pattern",
            "design_move": "adhd_declutter_foundation_design_move",
            "avoid_pitfall": "adhd_declutter_foundation_avoid_pitfall",
        },
    },
    section_slot_prompt_families={
        "Why Clutter Hits Harder With ADHD": {
            "core_idea": "adhd_declutter_mindset_core_idea",
            "why_it_matters": "adhd_declutter_mindset_why",
            "modern_shift": "adhd_declutter_mindset_shift",
        },
        "Micro Steps for Overwhelm and Task Paralysis": {
            "core_idea": "adhd_declutter_micro_core_idea",
            "why_it_matters": "adhd_declutter_micro_why",
            "modern_shift": "adhd_declutter_micro_shift",
            "focus_zone": "adhd_declutter_micro_focus_zone",
            "three_step_reset": "adhd_declutter_micro_three_step_reset",
            "maintenance_rule": "adhd_declutter_micro_maintenance_rule",
        },
        "Body Doubling, Visual Cues, and Getting Going": {
            "core_idea": "adhd_declutter_support_core_idea",
            "why_it_matters": "adhd_declutter_support_why",
            "modern_shift": "adhd_declutter_support_shift",
            "focus_zone": "adhd_declutter_support_focus_zone",
            "three_step_reset": "adhd_declutter_support_three_step_reset",
            "maintenance_rule": "adhd_declutter_support_maintenance_rule",
        },
        "Room by Room: Bedroom, Kitchen, and Entryway": {
            "common_problem": "adhd_declutter_room_problem",
            "what_to_change": "adhd_declutter_room_change",
            "modern_solution": "adhd_declutter_room_solution",
            "implementation_tip": "adhd_declutter_room_tip",
            "focus_zone": "adhd_declutter_room_focus_zone",
            "three_step_reset": "adhd_declutter_room_three_step_reset",
            "maintenance_rule": "adhd_declutter_room_maintenance_rule",
        },
        "Room by Room: Living Spaces, Paper, and Hidden Clutter": {
            "common_problem": "adhd_declutter_paper_problem",
            "what_to_change": "adhd_declutter_paper_change",
            "modern_solution": "adhd_declutter_paper_solution",
            "implementation_tip": "adhd_declutter_paper_tip",
            "focus_zone": "adhd_declutter_paper_focus_zone",
            "three_step_reset": "adhd_declutter_paper_three_step_reset",
            "maintenance_rule": "adhd_declutter_paper_maintenance_rule",
        },
        "Reset Rituals When Systems Break Down": {
            "core_idea": "adhd_declutter_reset_core_idea",
            "why_it_matters": "adhd_declutter_reset_why",
            "modern_shift": "adhd_declutter_reset_shift",
            "focus_zone": "adhd_declutter_reset_focus_zone",
            "three_step_reset": "adhd_declutter_reset_three_step_reset",
            "maintenance_rule": "adhd_declutter_reset_maintenance_rule",
        },
        "Support Scripts, Maintenance, and a Home You Can Trust": {
            "core_idea": "adhd_declutter_maintenance_core_idea",
            "why_it_matters": "adhd_declutter_maintenance_why",
            "modern_shift": "adhd_declutter_maintenance_shift",
            "focus_zone": "adhd_declutter_maintenance_focus_zone",
            "three_step_reset": "adhd_declutter_maintenance_three_step_reset",
            "maintenance_rule": "adhd_declutter_maintenance_rule",
        },
    },
    metadata_defaults={
        "title": "ADHD Decluttering Mastery",
        "subtitle": "Simple Tools to Conquer Clutter, Stop the Overwhelm, and Finally Feel Proud of Your Space",
        "short_description": "An ADHD-aware decluttering guide with low-shame systems, room-by-room strategy, and practical reset tools for overwhelmed adults.",
        "long_description": (
            "ADHD Decluttering Mastery is a practical, compassionate home guide for adults who feel stuck in clutter, "
            "task paralysis, doom piles, and systems that never seem to hold. Instead of rigid routines or shame-based "
            "organizing advice, it teaches ADHD-aware methods like micro-steps, body doubling, visual cues, room-by-room "
            "decluttering strategy, reset rituals, paper and digital clutter flow, and maintenance systems that can survive "
            "real life. The goal is not a perfect home. The goal is a home that feels calmer, easier to trust, and easier "
            "to reset when life gets messy again."
        ),
        "keywords": [
            "adhd decluttering book",
            "adhd home organization for adults",
            "task paralysis and clutter",
            "doom piles and paper clutter",
            "body doubling decluttering",
            "micro step organizing methods",
            "adhd friendly home reset",
        ],
        "category_suggestions": [
            "House & Home / Cleaning, Caretaking & Organizing",
            "Self-Help / Personal Growth / Happiness",
        ],
        "author_name": "NN Raggai",
    },
    qa_notes=[
        "Keep the book ADHD-aware, compassionate, and practical without using treatment or cure language.",
        "Avoid shame-based productivity advice and rigid systems that assume high consistency every day.",
        "Prefer low-friction support methods, room-by-room strategy, and reset language over abstract motivation.",
    ],
    generation_rules={
        "writing_space": "limited_and_supportive",
        "prompt_style": "compassionate, practical, clear, modern, non-shaming",
        "avoid": [
            "medical claims",
            "diagnosis language",
            "treatment language",
            "cure language",
            "clinical promises",
            "shame-based productivity language",
            "generic planner pages",
        ],
        "consistency_rules": [
            "Teach why ADHD adults get stuck before teaching what to do next.",
            "Use room-by-room systems, low-energy starts, and reset rituals throughout.",
            "Keep the interior guide-like and black-and-white friendly.",
            "Make the advice supportive and flexible rather than perfectionist or rigid.",
        ],
    },
)

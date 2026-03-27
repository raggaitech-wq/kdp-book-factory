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
            "page_template_ids": ["intro_text", "how_to_use", "intention_setting", "how_to_use"],
            "notes": "Keep setup pages concise, practical, and welcoming.",
        },
        {
            "title": "Daily Self-Reflection",
            "purpose": "Build a repeatable daily habit with varied reflective prompts and generous writing space.",
            "page_count": 60,
            "page_template_ids": ["daily_prompt_page_v1", "daily_prompt_page_v2"],
            "notes": "This is the core section and should provide the widest prompt variation.",
        },
        {
            "title": "Gratitude Practice",
            "purpose": "Encourage appreciation, perspective, and grounded reflection.",
            "page_count": 10,
            "page_template_ids": ["gratitude_list_page", "gratitude_reflection_page"],
            "notes": "Balance list-style gratitude with deeper reflection.",
        },
        {
            "title": "Goal Clarity and Intention Setting",
            "purpose": "Help the reader clarify goals, values, and actionable next steps.",
            "page_count": 8,
            "page_template_ids": ["goal_setting_page", "goal_breakdown_page"],
            "notes": "Support gentle planning without rigid productivity language.",
        },
        {
            "title": "Emotional Awareness Check-Ins",
            "purpose": "Support emotional noticing, trigger reflection, and thoughtful response.",
            "page_count": 8,
            "page_template_ids": ["emotion_checkin_page", "trigger_reflection_page"],
            "notes": "Keep language emotionally safe and non-clinical.",
        },
        {
            "title": "Weekly Reflection and Reset",
            "purpose": "Review the week and prepare for a calmer, clearer next week.",
            "page_count": 10,
            "page_template_ids": ["weekly_review_page", "weekly_planning_page"],
            "notes": "Close the loop with insight, reset, and intentional planning.",
        },
    ],
    allowed_template_ids=[
        "intro_text",
        "how_to_use",
        "intention_setting",
        "daily_prompt_page_v1",
        "daily_prompt_page_v2",
        "gratitude_list_page",
        "gratitude_reflection_page",
        "goal_setting_page",
        "goal_breakdown_page",
        "emotion_checkin_page",
        "trigger_reflection_page",
        "weekly_review_page",
        "weekly_planning_page",
    ],
    prompt_family_map={
        "intro_text": {
            "title": "journal_intro_titles",
            "welcome_message": "self_awareness",
            "encouragement": "confidence",
        },
        "how_to_use": {
            "title": "journal_guidance_titles",
            "how_to_use_guidance": "intention",
            "gentle_reminder": "rest_and_reset",
        },
        "intention_setting": {
            "title": "journal_intention_titles",
            "reflection_prompt": "intention",
            "commitment_prompt": "growth",
        },
        "daily_prompt_page_v1": {
            "title": "journal_daily_titles",
            "prompt_1": "self_awareness",
            "prompt_2": "patterns",
            "prompt_3": "growth",
            "free_write": "__blank_lines__",
        },
        "daily_prompt_page_v2": {
            "title": "journal_daily_titles",
            "prompt_1": "relationships",
            "prompt_2": "boundaries",
            "prompt_3": "confidence",
            "free_write": "__blank_lines__",
        },
        "gratitude_list_page": {
            "title": "journal_gratitude_titles",
            "gratitude_prompt": "gratitude",
            "perspective_prompt": "rest_and_reset",
            "free_write": "__blank_lines__",
        },
        "gratitude_reflection_page": {
            "title": "journal_gratitude_titles",
            "reflection_prompt": "gratitude",
            "meaning_prompt": "self_awareness",
            "free_write": "__blank_lines__",
        },
        "goal_setting_page": {
            "title": "journal_goal_titles",
            "goal_prompt": "growth",
            "values_prompt": "intention",
            "focus_prompt": "confidence",
        },
        "goal_breakdown_page": {
            "title": "journal_goal_titles",
            "big_goal_prompt": "growth",
            "small_steps_prompt": "patterns",
            "support_prompt": "boundaries",
        },
        "emotion_checkin_page": {
            "title": "journal_emotion_titles",
            "emotion_prompt": "emotional_awareness",
            "body_prompt": "emotional_awareness",
            "response_prompt": "rest_and_reset",
        },
        "trigger_reflection_page": {
            "title": "journal_emotion_titles",
            "trigger_prompt": "emotional_awareness",
            "pattern_prompt": "patterns",
            "boundary_prompt": "boundaries",
        },
        "weekly_review_page": {
            "title": "journal_weekly_titles",
            "review_prompt": "self_awareness",
            "gratitude_prompt": "gratitude",
            "lesson_prompt": "growth",
        },
        "weekly_planning_page": {
            "title": "journal_weekly_titles",
            "reset_prompt": "rest_and_reset",
            "intention_prompt": "intention",
            "focus_prompt": "confidence",
        },
    },
    metadata_defaults={
        "title": "Self-Reflection Journal for Adults",
        "subtitle": "A Guided Journal for Clarity, Emotional Awareness, and Weekly Reset",
        "short_description": "A practical guided journal for building a thoughtful self-reflection habit.",
        "long_description": (
            "A guided self-reflection journal for adults who want more clarity, emotional awareness, "
            "and consistent reflective habits. This journal uses practical prompts, gratitude pages, "
            "goal clarity exercises, emotional check-ins, and weekly reset pages to support calm, "
            "useful personal reflection without hype or exaggerated claims."
        ),
        "keywords": [
            "self-reflection journal for adults",
            "guided journal for personal growth",
            "emotional awareness journal",
            "gratitude and reflection journal",
            "weekly reset journal",
            "goal clarity journal",
            "thoughtful prompt journal",
        ],
        "category_suggestions": [
            "Self-Help / Journaling",
            "Self-Help / Personal Growth / Success",
        ],
        "author_name": "NN Raggai",
    },
    qa_notes=[
        "Avoid therapeutic or exaggerated self-help claims.",
        "Keep prompts practical, emotionally safe, and reflective.",
        "Flag generic filler and maintain a calm, non-judgmental tone.",
    ],
    generation_rules={
        "writing_space": "generous",
        "prompt_style": "calm, supportive, thoughtful, non-judgmental",
        "avoid": [
            "medical or therapeutic claims",
            "copyrighted quotations",
            "dense paragraphs",
            "judgmental language",
            "generic filler prompts",
        ],
        "consistency_rules": [
            "Keep each prompt page visually uncluttered.",
            "Use black-and-white friendly layouts only.",
            "Keep tone reflective, practical, and emotionally safe.",
            "Ensure each template can be reused across multiple pages.",
        ],
    },
    approved_cover_asset="data/assets/covers/self_reflection_journal_cover_approved.pdf",
)

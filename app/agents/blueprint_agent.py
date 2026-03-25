from __future__ import annotations

from app.core.schemas import BookBrief, Blueprint, BlueprintSection, PageTemplateSpec


def generate_blueprint(book_brief: BookBrief) -> Blueprint:
    sections = [
        BlueprintSection(
            title="Introduction and Journal Guide",
            purpose="Orient the reader and explain how to use the journal consistently.",
            page_count=4,
            page_template_ids=["intro_instruction", "values_focus"],
            notes="Keep setup pages concise and practical.",
        ),
        BlueprintSection(
            title="Daily Self-Reflection",
            purpose="Build a repeatable daily habit with guided prompts and writing space.",
            page_count=54,
            page_template_ids=["daily_reflection"],
            notes="This is the core section and should provide most of the writing pages.",
        ),
        BlueprintSection(
            title="Gratitude Practice",
            purpose="Encourage positive reflection through short gratitude exercises.",
            page_count=12,
            page_template_ids=["gratitude_log"],
            notes="Use simple prompts with generous blank space.",
        ),
        BlueprintSection(
            title="Goal Clarity and Intention Setting",
            purpose="Help the reader define priorities, goals, and next actions.",
            page_count=10,
            page_template_ids=["goal_clarity"],
            notes="Blend guided prompts with short planning fields.",
        ),
        BlueprintSection(
            title="Emotional Awareness Check-Ins",
            purpose="Support emotional naming, pattern recognition, and gentle self-observation.",
            page_count=10,
            page_template_ids=["emotion_check_in"],
            notes="Keep language calm and non-clinical.",
        ),
        BlueprintSection(
            title="Weekly Reflection and Reset",
            purpose="Provide a weekly structure for reviewing progress and resetting intentions.",
            page_count=10,
            page_template_ids=["weekly_reset"],
            notes="Use recap and reset prompts with room for action planning.",
        ),
    ]

    page_templates = [
        PageTemplateSpec(
            template_id="intro_instruction",
            template_name="Introduction Page",
            layout_type="guided_intro",
            prompt_slots=["welcome_message", "how_to_use", "encouragement"],
            instructions="Use short orientation copy and leave generous margins for readability.",
        ),
        PageTemplateSpec(
            template_id="values_focus",
            template_name="Values Focus Page",
            layout_type="guided_exercise",
            prompt_slots=["core_values", "current_focus", "intention"],
            instructions="Keep prompts short and reflective with open writing space.",
        ),
        PageTemplateSpec(
            template_id="daily_reflection",
            template_name="Daily Reflection Page",
            layout_type="single_day_prompt",
            prompt_slots=["prompt_1", "prompt_2", "prompt_3", "free_write"],
            instructions="Use 3 concise prompts and one larger free-writing area.",
        ),
        PageTemplateSpec(
            template_id="gratitude_log",
            template_name="Gratitude Practice Page",
            layout_type="list_prompt",
            prompt_slots=["gratitude_1", "gratitude_2", "gratitude_3", "reflection_note"],
            instructions="Keep the page uplifting, simple, and easy to repeat.",
        ),
        PageTemplateSpec(
            template_id="goal_clarity",
            template_name="Goal Clarity Page",
            layout_type="planning_prompt",
            prompt_slots=["priority_goal", "why_it_matters", "next_step", "obstacles"],
            instructions="Focus on clarity and action without sounding rigid or corporate.",
        ),
        PageTemplateSpec(
            template_id="emotion_check_in",
            template_name="Emotional Awareness Page",
            layout_type="check_in_prompt",
            prompt_slots=["current_emotion", "trigger", "body_signal", "gentle_response"],
            instructions="Avoid therapeutic claims and keep tone supportive.",
        ),
        PageTemplateSpec(
            template_id="weekly_reset",
            template_name="Weekly Reset Page",
            layout_type="review_and_plan",
            prompt_slots=["week_summary", "lesson_learned", "release", "next_focus"],
            instructions="Balance reflection on the past week with a simple next-step reset.",
        ),
    ]

    generation_rules = {
        "tone": book_brief.tone,
        "audience": book_brief.audience,
        "content_level": book_brief.content_level,
        "trim_size": book_brief.trim_size,
        "interior_style": book_brief.interior_style,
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
    }

    total_pages = sum(section.page_count for section in sections)

    return Blueprint(
        project_name=book_brief.project_name,
        sections=sections,
        page_templates=page_templates,
        generation_rules=generation_rules,
        total_pages=total_pages,
    )

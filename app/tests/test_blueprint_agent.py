import json
from pathlib import Path

from app.agents.blueprint_agent import generate_blueprint
from app.core.schemas import BookBrief


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_planner_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_declutter_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.dopamine_declutter_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_declutter_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_decluttering_mastery_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def test_generate_blueprint_returns_expected_project_name_and_page_total() -> None:
    book_brief = load_sample_brief()

    blueprint = generate_blueprint(book_brief)

    assert blueprint.project_name == "self-reflection-journal-v1"
    assert blueprint.total_pages == 100


def test_generate_blueprint_contains_expected_sections() -> None:
    book_brief = load_sample_brief()

    blueprint = generate_blueprint(book_brief)
    section_titles = [section.title for section in blueprint.sections]
    section_page_counts = [section.page_count for section in blueprint.sections]

    assert section_titles == [
        "Introduction and Journal Guide",
        "Daily Self-Reflection",
        "Gratitude Practice",
        "Goal Clarity and Intention Setting",
        "Emotional Awareness Check-Ins",
        "Weekly Reflection and Reset",
    ]
    assert section_page_counts == [4, 60, 10, 8, 8, 10]


def test_generate_blueprint_contains_templates_and_generation_rules() -> None:
    book_brief = load_sample_brief()

    blueprint = generate_blueprint(book_brief)
    template_ids = {template.template_id for template in blueprint.page_templates}

    assert {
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
    }.issubset(template_ids)
    assert blueprint.generation_rules["tone"] == book_brief.tone
    assert blueprint.generation_rules["trim_size"] == "8.5x11"
    assert "medical or therapeutic claims" in blueprint.generation_rules["avoid"]


def test_generate_blueprint_supports_adhd_planner_profile() -> None:
    book_brief = load_adhd_brief()

    blueprint = generate_blueprint(book_brief)

    assert blueprint.project_name == "adhd-daily-planner-v1"
    assert blueprint.total_pages == 110
    assert [section.page_count for section in blueprint.sections] == [4, 36, 14, 14, 14, 14, 14]
    assert blueprint.page_templates[0].template_id == "planner_intro_page"
    assert blueprint.generation_rules["profile_id"] == "adhd_planner"


def test_generate_blueprint_supports_dopamine_declutter_profile() -> None:
    book_brief = load_declutter_brief()

    blueprint = generate_blueprint(book_brief)

    assert blueprint.project_name == "dopamine-declutter-v1"
    assert blueprint.total_pages == 100
    assert blueprint.generation_rules["profile_id"] == "dopamine_declutter"
    assert [section.page_count for section in blueprint.sections] == [10, 10, 12, 14, 14, 14, 12, 14]
    assert [section.title for section in blueprint.sections][:3] == [
        "Why Clutter Feels So Loud",
        "Start Smaller Than Your Brain Expects",
        "Entryway Rescue and Daily Drop Zones",
    ]
    assert blueprint.page_templates[0].template_id == "guide_explainer_page"
    assert "journaling-style prompt pages" in blueprint.generation_rules["avoid"]
    assert "dopamine hacking promises" in blueprint.generation_rules["avoid"]


def test_generate_blueprint_supports_adhd_decluttering_mastery_profile() -> None:
    book_brief = load_adhd_declutter_brief()

    blueprint = generate_blueprint(book_brief)

    assert blueprint.project_name == "adhd-decluttering-mastery-v1"
    assert blueprint.total_pages == 100
    assert blueprint.generation_rules["profile_id"] == "adhd_decluttering_mastery"
    assert [section.page_count for section in blueprint.sections] == [12, 12, 12, 18, 16, 14, 16]
    assert [section.title for section in blueprint.sections][:3] == [
        "Why Clutter Hits Harder With ADHD",
        "Micro Steps for Overwhelm and Task Paralysis",
        "Body Doubling, Visual Cues, and Getting Going",
    ]
    assert "generic planner pages" in blueprint.generation_rules["avoid"]

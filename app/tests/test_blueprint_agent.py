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
    assert section_page_counts == [4, 54, 12, 10, 10, 10]


def test_generate_blueprint_contains_templates_and_generation_rules() -> None:
    book_brief = load_sample_brief()

    blueprint = generate_blueprint(book_brief)
    template_ids = {template.template_id for template in blueprint.page_templates}

    assert {
        "intro_instruction",
        "values_focus",
        "daily_reflection",
        "gratitude_log",
        "goal_clarity",
        "emotion_check_in",
        "weekly_reset",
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

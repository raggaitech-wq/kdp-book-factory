import json
from pathlib import Path

from app.agents.blueprint_agent import generate_blueprint
from app.agents.content_agent import generate_pages
from app.core.schemas import BookBrief


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_planner_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def test_generate_pages_returns_page_specs_for_every_blueprint_page() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)

    assert len(pages) == 100
    assert pages[0].page_number == 1
    assert pages[-1].page_number == 100


def test_generate_pages_rotates_templates_within_multi_template_section() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)

    assert pages[0].template_id == "intro_instruction"
    assert pages[1].template_id == "values_focus"
    assert pages[2].template_id == "intro_instruction"
    assert pages[3].template_id == "values_focus"


def test_generate_pages_prevents_exact_duplicate_prompt_text() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)
    all_prompt_text = [block.text for page in pages for block in page.blocks]

    assert len(all_prompt_text) == len(set(all_prompt_text))


def test_generate_pages_supports_adhd_planner_profile() -> None:
    book_brief = load_adhd_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)

    assert len(pages) == 110
    assert pages[0].template_id == "planner_intro_page"
    assert pages[4].template_id == "daily_priority_page"
    assert pages[-1].page_number == 110
    assert all(page.page_number == index for index, page in enumerate(pages, start=1))

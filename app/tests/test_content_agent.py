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


def load_declutter_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.dopamine_declutter_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_declutter_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_decluttering_mastery_v1.json")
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

    assert pages[0].template_id == "intro_text"
    assert pages[1].template_id == "how_to_use"
    assert pages[2].template_id == "intention_setting"
    assert pages[4].template_id == "daily_prompt_page_v1"
    assert pages[5].template_id == "daily_prompt_page_v2"


def test_generate_pages_prevents_exact_duplicate_prompt_text() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)
    all_prompt_text = [
        block.text
        for page in pages
        for block in page.blocks
        if block.prompt_label != "title"
    ]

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


def test_generate_pages_uses_journal_specific_write_space_copy() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)
    daily_page = next(page for page in pages if page.template_id == "daily_prompt_page_v1")
    free_write_block = next(block for block in daily_page.blocks if block.prompt_label == "free_write")

    assert "Use this space" in free_write_block.text or "Write" in free_write_block.text
    assert any(
        phrase in free_write_block.text
        for phrase in ["detail", "truth", "specific enough", "honest way", "real details"]
    )
    assert "planning details" not in free_write_block.text


def test_generate_pages_uses_more_specific_reflection_prompts() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)
    prompt_text = " ".join(
        block.text
        for page in pages
        for block in page.blocks
        if block.prompt_label.startswith("prompt") or block.prompt_label.endswith("prompt")
    )

    assert "What did you say yes to that did not feel like a true yes?" in prompt_text
    assert "What reaction of yours feels familiar enough to study, not just regret?" in prompt_text


def test_generate_pages_supports_dopamine_declutter_profile() -> None:
    book_brief = load_declutter_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)

    assert len(pages) == 100
    assert pages[0].template_id == "guide_explainer_page"
    assert pages[10].section_title == "Start Smaller Than Your Brain Expects"
    assert pages[20].section_title == "Entryway Rescue and Daily Drop Zones"
    assert pages[20].template_id in {"room_strategy_page", "declutter_case_study_page", "declutter_reset_blueprint_page"}
    prompt_text = " ".join(
        block.text
        for page in pages
        for block in page.blocks
        if block.prompt_label != "title"
    )
    assert any(
        phrase in prompt_text
        for phrase in [
            "People often think clutter is a storage problem when it is really an attention problem.",
            "Current pain-point discussions keep repeating the same barrier: people do not know where to start",
            "Paper becomes oppressive when every sheet feels temporary, important, and undecided at the same time.",
        ]
    )
    assert any(
        phrase in prompt_text
        for phrase in [
            "Use one intentional landing surface, one contained shoe limit, and one fast paper handoff.",
            "The strongest solution is to build the kitchen around flow: prep, cook, clean, and put away.",
            "Build a visible donation exit, a short weekly reset, and one in-one out rules for the categories that grow fastest.",
        ]
    )
    assert not any(block.prompt_label == "sketch_box" for page in pages for block in page.blocks)


def test_generate_pages_supports_adhd_decluttering_mastery_profile() -> None:
    book_brief = load_adhd_declutter_brief()
    blueprint = generate_blueprint(book_brief)

    pages = generate_pages(book_brief, blueprint)

    assert len(pages) == 100
    assert pages[0].template_id == "guide_explainer_page"
    assert pages[12].section_title == "Micro Steps for Overwhelm and Task Paralysis"
    assert pages[36].section_title == "Room by Room: Bedroom, Kitchen, and Entryway"
    assert pages[36].template_id in {"room_strategy_page", "declutter_case_study_page", "declutter_reset_blueprint_page"}

    prompt_text = " ".join(
        block.text
        for page in pages
        for block in page.blocks
        if block.prompt_label != "title"
    )
    assert "Traditional organizing advice often fails ADHD adults because it assumes stable energy and consistent follow-through." in prompt_text
    assert "Micro-steps work because they lower the emotional cost of starting." in prompt_text
    assert "Many ADHD adults do better when structure comes from outside the brain instead of being expected to appear from willpower alone." in prompt_text
    assert "ADHD clutter hotspots often form where routines are fast, repetitive, and easy to interrupt" in prompt_text

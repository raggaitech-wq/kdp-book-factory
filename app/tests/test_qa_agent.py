import json
from pathlib import Path

from app.agents.blueprint_agent import generate_blueprint
from app.agents.content_agent import generate_pages
from app.agents.qa_agent import run_qa
from app.core.schemas import BookBrief


def load_sample_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.self_reflection_journal_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_planner_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def load_adhd_declutter_brief() -> BookBrief:
    sample_path = Path("data/samples/book_brief.adhd_decluttering_mastery_v1.json")
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def test_run_qa_passes_for_generated_sample_content() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)

    report = run_qa(book_brief.project_name, blueprint, pages)

    assert report.project_name == book_brief.project_name
    assert report.score == 100
    assert report.overall_status == "passed"
    assert report.revision_targets == []
    assert len(report.checks) == 5


def test_run_qa_flags_duplicate_and_risky_content() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)

    pages[0].blocks[1].text = "You need therapy now."
    pages[1].blocks[1].text = "You need therapy now."

    report = run_qa(book_brief.project_name, blueprint, pages)

    assert report.score < 100
    assert report.overall_status == "needs_revision"
    assert len(report.revision_targets) >= 2
    issue_categories = {issue.category for check in report.checks for issue in check.issues}
    assert "repetition" in issue_categories
    assert "risk" in issue_categories


def test_run_qa_fails_when_structure_is_broken() -> None:
    book_brief = load_sample_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)

    broken_pages = pages[:-1]
    report = run_qa(book_brief.project_name, blueprint, broken_pages)

    assert report.overall_status == "failed"
    assert report.score < 100
    structure_check = next(check for check in report.checks if check.check_name == "structure")
    assert structure_check.passed is False


def test_run_qa_flags_adhd_specific_risk_and_filler_language() -> None:
    book_brief = load_adhd_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)

    pages[0].blocks[1].text = "This planner can diagnose ADHD and cure distraction."
    pages[0].blocks[2].text = "Just try harder and be more productive."

    report = run_qa(book_brief.project_name, blueprint, pages)

    assert report.score < 100
    issue_messages = [issue.message for check in report.checks for issue in check.issues]
    assert any("diagnose" in message or "cure" in message for message in issue_messages)
    assert any("Low-value generic filler" in message for message in issue_messages)


def test_run_qa_passes_for_generated_adhd_decluttering_mastery() -> None:
    book_brief = load_adhd_declutter_brief()
    blueprint = generate_blueprint(book_brief)
    pages = generate_pages(book_brief, blueprint)

    report = run_qa(book_brief.project_name, blueprint, pages)

    assert report.score == 100
    assert report.overall_status == "passed"

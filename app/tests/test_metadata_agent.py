import json
from pathlib import Path

from app.agents.metadata_agent import generate_metadata
from app.core.schemas import BookBrief


def load_sample_brief(path: str) -> BookBrief:
    sample_path = Path(path)
    return BookBrief.model_validate(json.loads(sample_path.read_text()))


def test_generate_metadata_for_self_reflection_journal() -> None:
    book_brief = load_sample_brief("data/samples/book_brief.self_reflection_journal_v1.json")

    metadata = generate_metadata(book_brief)

    assert metadata.title == "Self-Reflection Journal for Adults"
    assert len(metadata.keywords) == 7
    assert metadata.long_description is not None


def test_generate_metadata_for_adhd_planner() -> None:
    book_brief = load_sample_brief("data/samples/book_brief.adhd_planner_v1.json")

    metadata = generate_metadata(book_brief)

    assert metadata.title == "ADHD Daily Planner for Adults"
    assert "medical claims" not in metadata.description.lower()
    assert len(metadata.keywords) == 7
    assert metadata.category_suggestions


def test_generate_metadata_for_dopamine_declutter() -> None:
    book_brief = load_sample_brief("data/samples/book_brief.dopamine_declutter_v1.json")

    metadata = generate_metadata(book_brief)

    assert metadata.title == "Dopamine Declutter"
    assert metadata.subtitle == "The Simple System to Reset Your Mind and Home"
    assert metadata.author_name == "NN Raggai"
    assert len(metadata.keywords) == 7


def test_generate_metadata_for_adhd_decluttering_mastery() -> None:
    book_brief = load_sample_brief("data/samples/book_brief.adhd_decluttering_mastery_v1.json")

    metadata = generate_metadata(book_brief)

    assert metadata.title == "ADHD Decluttering Mastery"
    assert "cure" not in metadata.description.lower()
    assert metadata.author_name == "NN Raggai"
    assert len(metadata.keywords) == 7

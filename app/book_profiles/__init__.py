from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.core.schemas import BookBrief


@dataclass(frozen=True)
class BookProfile:
    profile_id: str
    display_name: str
    match_terms: tuple[str, ...]
    section_layout: list[dict[str, Any]]
    allowed_template_ids: list[str]
    prompt_family_map: dict[str, dict[str, str]]
    metadata_defaults: dict[str, Any]
    qa_notes: list[str]
    generation_rules: dict[str, Any]
    section_slot_prompt_families: dict[str, dict[str, str]] = field(default_factory=dict)
    approved_cover_asset: str | None = None

    def matches(self, book_brief: BookBrief) -> bool:
        haystack = " ".join(
            [
                book_brief.project_name,
                book_brief.niche,
                book_brief.book_type,
                book_brief.audience,
            ]
        ).lower()
        return any(term in haystack for term in self.match_terms)


from app.book_profiles.adhd_decluttering_mastery import ADHD_DECLUTTERING_MASTERY_PROFILE
from app.book_profiles.adhd_planner import ADHD_PLANNER_PROFILE
from app.book_profiles.dopamine_declutter import DOPAMINE_DECLUTTER_PROFILE
from app.book_profiles.self_reflection_journal import SELF_REFLECTION_JOURNAL_PROFILE


BOOK_PROFILES = [
    ADHD_DECLUTTERING_MASTERY_PROFILE,
    DOPAMINE_DECLUTTER_PROFILE,
    ADHD_PLANNER_PROFILE,
    SELF_REFLECTION_JOURNAL_PROFILE,
]


def get_book_profile(book_brief: BookBrief) -> BookProfile:
    for profile in BOOK_PROFILES:
        if profile.matches(book_brief):
            return profile
    return SELF_REFLECTION_JOURNAL_PROFILE

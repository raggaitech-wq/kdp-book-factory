from __future__ import annotations

from app.book_profiles import get_book_profile
from app.core.schemas import BookBrief, MetadataSpec


def generate_metadata(book_brief: BookBrief) -> MetadataSpec:
    profile = get_book_profile(book_brief)
    defaults = profile.metadata_defaults

    return MetadataSpec(
        title=str(defaults["title"]),
        subtitle=str(defaults["subtitle"]),
        description=str(defaults["long_description"]),
        short_description=str(defaults["short_description"]),
        long_description=str(defaults["long_description"]),
        keywords=list(defaults["keywords"]),
        categories=list(defaults["category_suggestions"]),
        category_suggestions=list(defaults["category_suggestions"]),
        author_name=str(defaults["author_name"]),
    )

from __future__ import annotations

from app.core.schemas import BookBrief, MetadataSpec


def generate_metadata(book_brief: BookBrief) -> MetadataSpec:
    title = "Self-Reflection Journal"
    subtitle = "A guided journal for clarity, emotional awareness, and personal growth"
    description = (
        "A guided self-reflection journal with thoughtful prompts, writing space, and "
        "weekly reset pages designed to help adults build a steady reflection habit."
    )
    keywords = [
        "self-reflection journal",
        "guided journal",
        "personal growth",
        "emotional awareness",
        "weekly reflection",
        "gratitude journal",
        "mindfulness prompts",
    ]
    categories = [
        "Self-Help / Journaling",
        "Self-Help / Personal Growth / Success",
    ]

    return MetadataSpec(
        title=title,
        subtitle=subtitle,
        description=description,
        keywords=keywords,
        categories=categories,
        author_name="KDP Book Factory",
    )

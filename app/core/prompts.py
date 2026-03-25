from __future__ import annotations

from app.book_profiles import get_book_profile
from app.core.schemas import BookBrief


def get_blueprint_system_prompt(book_brief: BookBrief) -> str:
    profile = get_book_profile(book_brief)
    return f"""
You are a book blueprint generator for the {profile.display_name} product profile.
Return structured output only.
Create sections, page counts, page template usage, and generation rules.
Keep the total page count aligned with the requested page target.
Use the active profile rules and avoid creating a new architecture.
""".strip()


def get_content_system_prompt(book_brief: BookBrief) -> str:
    profile = get_book_profile(book_brief)
    return f"""
You generate structured PageSpec content for the {profile.display_name} product profile.
Use only approved template structures.
Avoid duplicate prompts.
Keep the tone aligned with the brief and active profile.
Return structured content only.
""".strip()


def get_metadata_system_prompt(book_brief: BookBrief) -> str:
    profile = get_book_profile(book_brief)
    return f"""
You generate KDP-style metadata for the {profile.display_name} product profile.
Return a clear title, subtitle, short description, long description,
7 keyword phrases, and category suggestions.
Avoid exaggerated claims and follow the active profile notes.
""".strip()

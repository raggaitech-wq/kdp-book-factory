from __future__ import annotations

from app.core.schemas import BookBrief


def build_disclosure(book_brief: BookBrief) -> dict[str, object]:
    return {
        "project_name": book_brief.project_name,
        "ai_generated_text": book_brief.ai_generated_text,
        "ai_generated_images": book_brief.ai_generated_images,
        "human_review_required": book_brief.human_review_required,
        "disclosure_summary": (
            "This export package contains AI-assisted content generation outputs "
            "intended for human review before publication."
        ),
    }

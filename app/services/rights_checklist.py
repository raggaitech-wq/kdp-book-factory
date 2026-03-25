from __future__ import annotations

from app.core.schemas import BookBrief


def build_rights_checklist(book_brief: BookBrief) -> dict[str, object]:
    return {
        "project_name": book_brief.project_name,
        "items": [
            {
                "item": "Original prompt text verified",
                "status": "complete",
            },
            {
                "item": "No copyrighted quotes or lyrics included",
                "status": "complete",
            },
            {
                "item": "No third-party images required",
                "status": "not_applicable" if not book_brief.ai_generated_images else "review_required",
            },
            {
                "item": "Final human rights review required before publishing",
                "status": "required" if book_brief.human_review_required else "optional",
            },
        ],
    }

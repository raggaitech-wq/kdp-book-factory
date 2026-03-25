from __future__ import annotations


def build_page_preview_context(project_name: str, page: dict, total_pages: int) -> dict:
    page_number = page["page_number"]
    return {
        "project_name": project_name,
        "page": page,
        "page_number": page_number,
        "previous_page": page_number - 1 if page_number > 1 else None,
        "next_page": page_number + 1 if page_number < total_pages else None,
        "total_pages": total_pages,
        "block_preview": [block["text"] for block in page.get("blocks", [])],
    }

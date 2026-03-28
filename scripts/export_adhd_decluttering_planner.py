from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.renderers.planner_pdf_renderer import PlannerExportSpec, render_planner_pdf


PROJECT_SLUG = "adhd-decluttering-planner"
SOURCE_MARKDOWN = Path("data/planners/adhd_decluttering_planner.md")
EXPORT_DIR = Path("data/exports") / PROJECT_SLUG


def main() -> None:
    if not SOURCE_MARKDOWN.exists():
        raise FileNotFoundError(f"Missing planner source: {SOURCE_MARKDOWN}")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    markdown_text = SOURCE_MARKDOWN.read_text(encoding="utf-8")

    pdf_path = EXPORT_DIR / "interior.pdf"
    copied_source = EXPORT_DIR / SOURCE_MARKDOWN.name
    notes_path = EXPORT_DIR / "kdp_interior_notes.json"
    metadata_path = EXPORT_DIR / "planner_metadata.json"

    render_planner_pdf(markdown_text, pdf_path)
    shutil.copyfile(SOURCE_MARKDOWN, copied_source)

    notes_path.write_text(json.dumps(PlannerExportSpec().__dict__, indent=2), encoding="utf-8")
    metadata_path.write_text(
        json.dumps(
            {
                "title": "Declutter Your ADHD Brain & Home Planner",
                "subtitle": "A Simple, Shame-Free Action Planner to Help You Start, Reset, Track Progress, and Feel More in Control",
                "author": "NN Raggai",
                "format": "landscape planner interior",
                "trim_size": '17" x 11" spread with bleed',
            },
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

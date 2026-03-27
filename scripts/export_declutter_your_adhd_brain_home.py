from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.renderers.manuscript_pdf_renderer import ManuscriptExportSpec, render_manuscript_pdf


PROJECT_SLUG = "declutter-your-adhd-brain-home"
EXPORT_DIR = Path("data/exports") / PROJECT_SLUG
SOURCE_MARKDOWN = Path("data/manuscripts/declutter_your_adhd_brain_home.md")


def main() -> None:
    if not SOURCE_MARKDOWN.exists():
        raise FileNotFoundError(f"Missing manuscript source: {SOURCE_MARKDOWN}")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    markdown_text = SOURCE_MARKDOWN.read_text(encoding="utf-8")

    pdf_path = EXPORT_DIR / "interior.pdf"
    manuscript_copy_path = EXPORT_DIR / SOURCE_MARKDOWN.name
    notes_path = EXPORT_DIR / "kdp_interior_notes.json"
    metadata_path = EXPORT_DIR / "manuscript_metadata.json"

    render_manuscript_pdf(markdown_text, pdf_path)
    shutil.copyfile(SOURCE_MARKDOWN, manuscript_copy_path)

    notes_path.write_text(
        json.dumps(ManuscriptExportSpec().__dict__, indent=2),
        encoding="utf-8",
    )
    metadata_path.write_text(
        json.dumps(
            {
                "title": "Declutter Your ADHD Brain & Home",
                "subtitle": "Simple, Shame-Free Systems to Beat Overwhelm, Get Organized, and Feel in Control Again",
                "author": "NN Raggai",
                "format": "paperback interior",
                "trim_size": "6x9",
            },
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

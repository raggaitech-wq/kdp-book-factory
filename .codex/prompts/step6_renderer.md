Implement the PDF renderer for the KDP Book Factory.

Context:
- The repo builds an internal Amazon KDP medium-content book generation system.
- The first supported product is self-reflection-journal-v1.
- Pages are represented as PageSpec objects from app/core/schemas.py.
- Rendering must happen only after QA passes.

Goal:
Build a deterministic ReportLab renderer that converts approved PageSpec objects into a print-ready interior PDF.

Files to implement:
- app/renderers/layout_utils.py
- app/renderers/block_renderers.py
- app/renderers/pdf_renderer.py
- app/tests/test_pdf_renderer.py

Page requirements:
- trim size: 8.5 x 11 inches
- page size in points: 612 x 792
- margins: 54 points on all sides
- title font size: 18
- body font size: 12
- page number font size: 10
- writing line spacing: 22

Renderer responsibilities:
1. Create the PDF canvas
2. Render one page per PageSpec
3. Draw title at the top
4. Render content blocks in order
5. Draw writing lines where required
6. Add page number at the bottom
7. Save the PDF to disk

Supported content block types:
- paragraph
- prompt_question
- short_prompt
- writing_lines
- bullet_group
- notes_section
- emotion_scale
- steps_list

Implementation rules:
- the renderer must not invent or modify content
- the renderer must not do QA
- use helper functions for each block type
- estimate vertical space before drawing
- flag or raise on overflow instead of silently clipping

Functions to expose:
- render_pdf(pages: list[PageSpec], output_path: str) -> str

Tests must verify:
- PDF file is created
- page count matches input pages
- page numbers render consistently
- overflow is detected for oversized content

Done when:
- the renderer can generate a stable interior PDF for the self-reflection journal
- the code is modular and testable
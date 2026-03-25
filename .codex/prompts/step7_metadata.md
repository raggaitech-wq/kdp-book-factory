Implement metadata generation and export packaging for the KDP Book Factory.

Context:
- The repo builds an internal Amazon KDP medium-content book generation system.
- The first supported product is self-reflection-journal-v1.
- The pipeline already has BookBrief, Blueprint, PageSpec, and QAReport objects.
- The output must be packaged for internal review and KDP preparation.

Goal:
Build the metadata agent and export package system.

Files to implement:
- app/agents/metadata_agent.py
- app/services/disclosure.py
- app/services/rights_checklist.py
- app/services/source_manifest.py
- app/services/export_packager.py
- app/tests/test_export_packager.py

Metadata requirements:
Generate a MetadataSpec with:
- project_name
- title
- subtitle
- short_description
- long_description
- keywords (exactly 7 keyword phrases)
- category_suggestions
- audience
- language
- trim_size
- page_count
- content_level
- ai_generated_text
- ai_generated_images
- human_review_required
- version

Product context:
- guided self-reflection journal
- adults
- calm, supportive tone
- no exaggerated or unsupported claims

Disclosure requirements:
Create disclosure.json with fields for:
- ai_generated_text
- ai_generated_images
- ai_assisted_only
- human_review_completed
- review_notes

Rights checklist requirements:
Create rights_checklist.json with checks for:
- third-party licensed content
- trademark-heavy references
- copyrighted characters
- final human review completion

Source manifest requirements:
Create source_manifest.json that maps the package files and version.

Export package requirements:
Write all assets to:
data/exports/<project_name>/

The package must include:
- book_brief.json
- blueprint.json
- pages.json
- qa_report.json
- metadata.json
- disclosure.json
- rights_checklist.json
- source_manifest.json
- interior.pdf
- listing_copy.txt

listing_copy.txt must be human-readable and include:
- title
- subtitle
- short description
- long description
- keywords
- category suggestions

Implementation rules:
- keep metadata clear and readable
- avoid keyword stuffing
- avoid unsupported promises
- keep export packaging deterministic

Done when:
- a complete export package is written for the self-reflection journal
- tests confirm expected files exist and match the manifest
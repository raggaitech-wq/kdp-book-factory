Implement the internal review dashboard for the KDP Book Factory.

Context:
- The repo builds an internal Amazon KDP medium-content book generation system.
- The first supported product is self-reflection-journal-v1.
- Export packages are stored in data/exports/<project_name>/
- The dashboard should use export files as the source of truth.

Goal:
Build a simple Jinja-based review dashboard for reviewing generated books before final approval.

Files to implement:
- app/services/review_service.py
- app/services/preview_generation.py
- app/api/routes_review.py
- app/templates/review/projects.html
- app/templates/review/project_detail.html
- app/templates/review/page_review.html
- app/templates/review/metadata_editor.html
- app/templates/review/final_approval.html
- app/static/review.css
- app/tests/test_review_dashboard.py

Dashboard screens:
1. Project list
2. Project detail
3. Page review
4. Metadata editor
5. Final approval

Project list requirements:
- list available export projects
- show project name
- show status
- show QA score
- show open link

Project detail requirements:
- show project summary
- show QA summary
- show page review progress
- show metadata approval status
- show links to files like interior.pdf and metadata.json

Page review requirements:
- show page number
- show page title
- show page type
- show page preview if available
- show structured content if preview is unavailable
- allow approve
- allow reject with note
- allow regenerate page

Metadata editor requirements:
- load metadata.json
- allow editing title, subtitle, descriptions, keywords, categories
- save changes back to metadata.json
- allow metadata approval

Final approval requirements:
- final approval should require:
  - QA passed
  - metadata approved
  - no unresolved rejected pages
  - disclosure exists
  - rights checklist exists

Preview generation requirements:
- generate one PNG preview per PDF page
- store previews under:
  data/exports/<project_name>/previews/

Implementation rules:
- keep the UI simple and practical
- use Jinja templates and standard FastAPI routing
- do not over-engineer styling
- keep source of truth in exported files and review state files
- page regeneration should preserve page identity fields

Routes to implement:
- GET /review/projects
- GET /review/projects/{project_name}
- GET /review/projects/{project_name}/pages/{page_number}
- POST /review/projects/{project_name}/pages/{page_number}/approve
- POST /review/projects/{project_name}/pages/{page_number}/reject
- POST /review/projects/{project_name}/pages/{page_number}/regenerate
- GET /review/projects/{project_name}/metadata
- POST /review/projects/{project_name}/metadata/save
- POST /review/projects/{project_name}/approve-final

Tests must cover:
- project list loads
- project detail loads from export files
- page approval persists
- metadata save persists
- final approval enforces requirements

Done when:
- a generated project can be opened, reviewed, edited, and approved from the browser
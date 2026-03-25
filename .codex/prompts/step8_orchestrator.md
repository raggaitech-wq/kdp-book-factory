Implement the orchestration layer and API for the KDP Book Factory.

Context:
- The repo builds an internal Amazon KDP medium-content book generation system.
- The first supported product is self-reflection-journal-v1.
- The pipeline stages are:
  BookBrief -> Blueprint -> Pages -> QA -> PDF -> Metadata -> Export

Goal:
Create a service that runs the full book pipeline end to end, plus the main FastAPI routes.

Files to implement:
- app/services/revision_service.py
- app/services/orchestration.py
- app/api/main.py
- app/api/routes_books.py
- app/tests/test_orchestration.py

Pipeline requirements:
1. Validate the BookBrief
2. Generate the Blueprint
3. Generate Pages
4. Run QA
5. If QA score is between 75 and 84, revise only flagged pages once
6. Rerun QA after revision if revision happened
7. If QA fails badly, stop and return qa_failed
8. Render the PDF
9. Generate Metadata
10. Package exports
11. Return a structured result summary

Revision service requirements:
- regenerate only flagged pages
- preserve page_number
- preserve section_name
- preserve page_type
- preserve template_id
- return updated page list

API requirements:
Implement:
- GET /health
- POST /books/run
- POST /books/blueprint
- POST /books/pages
- POST /books/qa

Response requirements:
Return clear status values such as:
- completed
- blueprint_failed
- content_failed
- qa_failed
- render_failed
- export_failed

The full pipeline response should include:
- project_name
- status
- qa_score
- qa_pass
- revision_attempted
- output_folder
- files

Implementation rules:
- routes should stay thin
- orchestration logic should live in services
- keep error handling explicit
- add useful logging at each stage

Tests must cover:
- successful full run
- QA fail stop
- QA revision pass
- renderer failure handling
- export package creation

Done when:
- POST /books/run can process the sample self-reflection journal BookBrief from end to end
- the API is clean and testable
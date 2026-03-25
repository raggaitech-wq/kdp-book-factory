Implement the QA layer for the KDP Book Factory.

Context:
- The repo builds an internal Amazon KDP medium-content book generation system.
- The first supported product is self-reflection-journal-v1.
- The key schemas already exist in app/core/schemas.py.
- The QA system must validate generated PageSpec objects before PDF rendering.

Goal:
Build a modular QA system for generated journal pages.

Files to implement:
- app/qa/structure_checker.py
- app/qa/repetition_checker.py
- app/qa/content_quality_checker.py
- app/qa/template_integrity_checker.py
- app/qa/risk_checker.py
- app/agents/qa_agent.py
- app/tests/test_qa_agent.py

Requirements:
1. Structure checker must validate:
   - total generated pages match blueprint total_pages
   - page numbers are sequential starting from 1
   - each section has the expected number of pages
   - each page has non-empty content_blocks
   - each page_type/template_id is valid

2. Repetition checker must detect:
   - exact duplicate prompt text
   - near-duplicate prompt text using simple normalized similarity
   - repeated titles used too often
   - template repetition streaks that are too long

3. Content quality checker must detect:
   - prompts that are too short
   - generic filler prompts
   - weak or vague titles
   - tone mismatch for a calm, supportive, reflective journal

4. Template integrity checker must validate:
   - each page follows the required content block structure for its template_id
   - required block types are present
   - malformed or missing fields are flagged

5. Risk checker must flag:
   - medical claims
   - legal claims
   - trademark-heavy references
   - copyrighted characters
   - audience-inappropriate language

6. QA agent must:
   - run all checkers
   - combine issues
   - assign a score out of 100
   - decide pass/fail
   - produce revision targets for flagged pages

Scoring rules:
- pass threshold: 85
- review threshold: 75
- any critical risk failure should fail the draft

Implementation rules:
- keep functions small and explicit
- use the existing Pydantic schemas
- avoid over-engineering
- make the QA output deterministic and testable

Done when:
- qa_agent returns a valid QAReport
- tests cover good and bad cases
- the code is clear and easy to extend
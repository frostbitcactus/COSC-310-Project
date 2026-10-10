# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`, `app/tests/menu_item_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped me understand Python functions, Pydantic configuration, validators, rounding, assertions, fixtures, and parameterized tests.
- **Checks:** 35 schema tests passed. Full suite: 56 passed, 1 existing restaurant-router test failed, and 1 dependency warning.
- **PR:** #85; related to issue #56.

## M1 - Issues #57, #61, #59, and #63

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/repositories/menu_item_write_repository.py`, `frontend/menu-item-form.html`, `frontend/menu-item-form.css`, and `frontend/js/menu-item-*.js`.
- **Use:** Helped explain validation, partial updates, file handling, tests, and frontend requests.
- **Checks:** Codex ran 71 menu-related Python tests, including the 35 existing creation-schema tests, and 31 frontend JavaScript tests. Full Python suite: 92 passed, 1 existing restaurant-router test failed, and 1 dependency warning. Browser add/edit checks used simulated API responses. Final checks against the team's real menu endpoints remain outstanding.
- **Status:** Work is on a separate branch. Shared read-model and endpoint integration remain pending. These notes do not imply team approval.

## M1 — Issue #60: Menu-item update schema

- Student: David Ibie (@davidibie)
- Label: AI-ASSISTED
- Tool: OpenAI Codex
- Files: app/schemas/menu_item_update.py
- Fictional scenario: AI helped explain class methods, field validators, and model validators. The explanations covered keeping omitted fields unchanged, rejecting explicitly submitted None values, and rounding prices.
- Validation: 23 update-schema tests passed.

## M1 - Tests for issues #57, #60, #61, #59, and #63

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `app/tests/menu_item_update_schema_test.py`, `app/tests/menu_item_write_repository_test.py`, `frontend/tests/menu-item-logic.test.mjs`, `frontend/tests/menu-item-form.test.mjs`
- **Use:** The initial versions of these tests were written by AI.

# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`, `app/tests/menu_item_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped me understand Python functions and how they work, including Pydantic configuration, validators, rounding, assertions, fixtures, and parameterized tests. Codex also wrote the initial schema and tests and updated the price rounding at my request.
- **Checks:** 35 schema tests passed. Full suite: 56 passed, 1 existing restaurant-router test failed, and 1 dependency warning.
- **PR:** #85; related to issue #56.

## M1 - Issues #57, #60, #61, #59, and #63

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/schemas/menu_item_update.py`, `app/repositories/menu_item_write_repository.py`, their tests under `app/tests/`, `frontend/menu-item-form.html`, `frontend/menu-item-form.css`, `frontend/js/menu-item-*.js`, and `frontend/tests/`.
- **Use:** Codex wrote the initial update schema, repository write operations, add/edit forms, and tests at my request. The implementation uses our agreed schema and separates my write work from the menu-reading work. The accompanying walkthrough explains Python functions, validation, partial updates, file handling, tests, and frontend requests. My code walkthrough is still pending; this entry does not claim that I have already independently explained or validated every part.
- **Checks:** Codex ran 71 menu-related Python tests, including the 35 existing creation-schema tests, and 31 frontend JavaScript tests. Full Python suite: 92 passed, 1 existing restaurant-router test failed, and 1 dependency warning. Browser add/edit checks used simulated API responses. Final checks against the team's real menu endpoints remain outstanding.
- **Status:** Work is on a separate branch. Shared read-model and endpoint integration remain pending. These notes do not imply team approval.

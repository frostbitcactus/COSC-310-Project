# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`, `app/tests/menu_item_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped me understand Python functions, Pydantic configuration, validators, rounding, assertions, fixtures, and parameterized tests.
- **Checks:** 35 schema tests passed. Full suite: 56 passed, 1 existing restaurant-router test failed, and 1 dependency warning.
- **PR:** #85 (merged); related to issue #56.


## M1 - Issue #58

- **Student:** David Ibie (@davidibie)
- **Files:** `app/services/menu_item_write_service.py`, `app/routes/menu_item_write_router.py`, `app/core/config.py`, `app/main.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped with Python functions, service rules, configurable file paths, API responses, and connecting the service to the repository.
- **Checks:** Creation branch 125 passed, 1 existing dependency warning.


## M1 - Issue #57

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/repositories/menu_item_write_repository.py`
- **Use:** Helped explain validation, partial updates, file handling, tests, and frontend requests.
- **Scope:** repository: Add menu-item creation, duplicate-ID checks, safe writes, and isolated creation tests.
- **Checks:** Task-specific checks are recorded in `docs/task-57-validation.md`. Final real-endpoint integration remains pending for frontend tasks.


## M1 - Issue #59

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `frontend/menu-item-form.html`, `frontend/menu-item-form.css`, `frontend/js/menu-item-*.js`
- **Use:** The initial versions of the frontend files were written by AI.
- **Scope:** frontend: Add menu-item creation form, input validation, error feedback, and duplicate-submit tests.
- **Checks:** Task-specific checks are recorded in `docs/task-59-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Issue #60

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/schemas/menu_item_update.py`
- **Use:** Helped explain validation, partial updates, file handling, tests, and frontend requests.
- **Scope:** schema: Add partial menu-item updates with rounding, protected fields, and explicit-null rejection.
- **Checks:** Task-specific checks are recorded in `docs/task-60-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Issue #61

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/repositories/menu_item_write_repository.py`
- **Use:** Helped explain validation, partial updates, file handling, tests, and frontend requests.
- **Scope:** repository: Add menu-item partial updates with restaurant matching and preservation tests.
- **Checks:** Task-specific checks are recorded in `docs/task-61-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Issue #62

- **Student:** David Ibie (@davidibie)
- **Files:** `app/services/menu_item_write_service.py`, `app/routes/menu_item_write_router.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped with Python functions, service rules, configurable file paths, API responses, and connecting the service to the repository.
- **Checks:** Update branch 173 passed, 1 existing dependency warning.

## M1 - Issue #63

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `frontend/js/menu-item-*.js`
- **Use:** The initial versions of the frontend files were written by AI.
- **Scope:** frontend: Add edit prefill, PATCH requests, changed-field updates, and edit tests.
- **Checks:** Task-specific checks are recorded in `docs/task-63-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Test files

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `frontend/tests/menu-item-logic.test.mjs`, `frontend/tests/menu-item-form.test.mjs`, `app/tests/menu_item_write_repository_test.py`, `app/tests/menu_item_update_schema_test.py`
- **Use:** The initial versions of these tests were written by AI.

## M1 - Issue #20

- **Student:** Ammaar Mahmoud (@frostbitcactus)
- **Files:** `app/schemas/menu_item.py`, `app/tests/conftest.py`, `app/tests/menu_item_reading_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** Claude Code (Anthropic)
- **Use:** Helped explain inheritance, model configuration, validators, pytest fixtures, and how shared example records should be structured.
- **Checks:** 16 new schema tests passed. Full suite: 73 passed, 1 dependency warning.
- **PR:** Related to issue #20.


## M1 - Issue #51

- **Student:** Ammaar Mahmoud (@frostbitcactus)
- **Files:** `app/repositories/menu_item_read_repository.py`, `app/core/config.py`, `app/tests/menu_item_read_repository_test.py`, `app/tests/conftest.py`
- **Label:** AI-ASSISTED
- **Tool:** Claude Code (Anthropic)
- **Use:** Explained the repository layer's responsibility, why the repository returns the stored `MenuItem` model, configurable data paths, and isolating test data with `tmp_path` fixtures.
- **Checks:** 5 menu read repository tests passed. Full suite: 118 passed, 1 dependency warning.

## M1 - Issue #53

- **Student:** Ammaar Mahmoud (@frostbitcactus)
- **Files:** `frontend/menu.html`, `frontend/js/menu.js`, `frontend/js/api.js`, `frontend/mocks/menu_items.json`, `frontend/styles.css`, `app/tests/frontend_test.py`
- **Label:** AI-ASSISTED
- **Tool:** Claude Code (Anthropic)
- **Use:** Explained reading IDs from the URL query string, handling loading, empty, not-found, and error states, using mock mode, and why `textContent` is used instead of inserting HTML.
- **Checks:** 2 new frontend tests passed; page states verified manually against mock data and the live API. Full suite: 118 passed, 1 dependency warning.


## M1 - Issue #54

- **Student:** Ammaar Mahmoud (@frostbitcactus)
- **Files:** `app/repositories/menu_item_read_repository.py`, `app/services/menu_item_read_service.py`, `app/routes/menu_item_router.py`, `app/tests/menu_item_read_repository_test.py`
- **Label:** AI-ASSISTED
- **Tool:** Claude Code (Anthropic)
- **Use:** Explained looking up an item by both item and restaurant ID, why an item from another restaurant returns 404, and documenting 404 responses for `/docs`.
- **Checks:** 12 new item lookup tests passed. Full suite: 131 passed, 1 dependency warning.


## M1 - Creation endpoint test files

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/menu_write_fixtures.py`, `app/tests/menu_item_create_endpoint_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** The initial versions of these tests were written by AI.
- **Checks:** Tests use temporary files and check valid requests, rejected inputs, missing resources, category rules, and preservation of stored records.


## M1 - Update endpoint test files

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/menu_item_update_endpoint_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** The initial versions of these tests were written by AI.
- **Checks:** Tests use temporary files and check valid requests, rejected inputs, missing resources, category rules, and preservation of stored records.

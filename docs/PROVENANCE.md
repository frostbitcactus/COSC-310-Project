# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`, `app/tests/menu_item_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped me understand Python functions and how they work, including Pydantic configuration, validators, rounding, assertions, fixtures, and parameterized tests. Codex also wrote the initial schema and tests and updated the price rounding at my request.
- **Checks:** 35 schema tests passed. Full suite: 56 passed, 1 existing restaurant-router test failed, and 1 dependency warning.
- **PR:** #85 (merged); related to issue #56.

## M1 - Issue #57

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/repositories/menu_item_write_repository.py`, `app/tests/menu_item_write_repository_test.py`
- **Use:** Codex wrote the initial implementation and tests at my request, then separated this task from the combined branch. The personal walkthrough explains the code; my complete walkthrough is still in progress.
- **Scope:** repository: Add menu-item creation, duplicate-ID checks, safe writes, and isolated creation tests.
- **Checks:** Task-specific checks are recorded in `docs/task-57-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Issue #60

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/schemas/menu_item_update.py`, `app/tests/menu_item_update_schema_test.py`
- **Use:** Codex wrote the initial implementation and tests at my request, then separated this task from the combined branch. The personal walkthrough explains the code; my complete walkthrough is still in progress.
- **Scope:** schema: Add partial menu-item updates with rounding, protected fields, and explicit-null rejection.
- **Checks:** Task-specific checks are recorded in `docs/task-60-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

## M1 - Issue #61

- **Student:** David Ibie (@davidibie)
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Files:** `app/repositories/menu_item_write_repository.py`, `app/tests/menu_item_write_repository_test.py`
- **Use:** Codex wrote the initial implementation and tests at my request, then separated this task from the combined branch. The personal walkthrough explains the code; my complete walkthrough is still in progress.
- **Scope:** repository: Add menu-item partial updates with restaurant matching and preservation tests.
- **Checks:** Task-specific checks are recorded in `docs/task-61-validation.md`. Final real-endpoint integration remains pending for frontend tasks.

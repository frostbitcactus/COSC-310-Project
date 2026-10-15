# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`, `app/tests/menu_item_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped me understand Python functions and how they work, including Pydantic configuration, validators, rounding, assertions, fixtures, and parameterized tests. Codex also wrote the initial schema and tests and updated the price rounding at my request.
- **Checks:** 35 schema tests passed. Full suite: 56 passed, 1 existing restaurant-router test failed, and 1 dependency warning.
- **PR:** Not opened yet; related to issue #56.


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
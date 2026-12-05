# Provenance

## M1 - Issue #56

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/menu_item.py`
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
- **Use:** AI wrote the tests and helped explain them.

## M1 - Issue #20

- **Student:** Ammaar Mahmoud (@frostbitcactus)
- **Files:** `app/schemas/menu_item.py`, `app/tests/conftest.py`, `app/tests/menu_item_reading_schema_test.py`
- **Label:** AI-ASSISTED
- **Tool:** Claude Code (Anthropic)
- **Use:** Helped explain inheritance, model configuration, validators, pytest fixtures, and how shared example records should be structured.
- **Checks:** 16 new schema tests passed. Full suite: 73 passed, 1 dependency warning.
- **PR:** Related to issue #20.

## M1 - Issue #18

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/index.html`, `frontend/styles.css`, `frontend/js/api.js`, `frontend/js/restaurants.js`, `app/main.py`, `app/tests/frontend_test.py`
- **Label:** AI-GENERATED
- **Tool:** ChatGPT (OpenAI)
- **Use:** ChatGPT generated the initial frontend code, including the HTML structure, CSS styling, restaurant cards, and JavaScript functionality. AI also helped me understand how to organize the frontend files and connect them to our FastAPI backend.
- **Scope:** AI was used to generate the frontend foundation and provide guidance on API integration. I worked on connecting parts of the frontend to the existing API, integrating the code into our project, and making adjustments to ensure everything worked together.
- **Checks:** Manually tested the frontend through FastAPI to verify that the restaurant listing loaded and displayed restaurant information correctly.
- **PR:** Related to issue #18.

## M1 - Issue #36

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/tests/test_restaurant_listing_health.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** Helped explain how to test restaurant listing and health endpoints with pytest, understand assertions, and run targeted tests and the full test suite.
- **Scope:** Added or checked automated tests for the restaurant listing and health endpoints.
- **Checks:** 3 targeted tests passed. Full suite: 65 passed, 1 warning.
- **PR:** Related to issue #36; PR number/status not confirmed.

## M1 - Issue #38

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/restauraunt_service.py`, `app/tests/test_restaurant_search_filter.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** Helped me understand and test case-insensitive restaurant name searching, cuisine filtering, and how both filters work together.
- **Scope:** Restaurant search/filter rules, including partial name matches, exact cuisine matches ignoring case, combined filters, and empty results.
- **Checks:** 5 search/filter tests passed. Full suite: 62 passed, 1 warning. Search/filter work was associated with commit `59f7c82`.
- **PR:** Related to issue #38 and PR #84.

## M1 - Issue #39

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/tests/restaurant_router_test.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** Helped explain FastAPI's optional `name` and `cuisine` query parameters, review endpoint behavior, and understand and test router requests with pytest and Swagger.
- **Scope:** Tested name searches, cuisine filters, combined filtering, empty results, and numeric search inputs for the existing `/restaurants` endpoint.
- **Checks:** 14 router tests passed with 1 dependency warning. Four API requests were also checked in Swagger and returned HTTP 200.
- **PR:** Related to issue #39.

## M1 - Issue #40

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/js/restaurants.js`, `frontend/js/api.js`, `frontend/index.html`, `app/tests/frontend_test.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** Helped me review the search box and cuisine controls, understand how to display filtered restaurant cards, and check loading, no-results, and error messages.
- **Scope:** Frontend restaurant search/filter controls and related checks. The earlier version filtered results locally in JavaScript; sending the filters to the live API still required verification.
- **Checks:** 7 frontend tests passed. Full suite: 143 passed, 1 warning. These results did not by themselves verify every required UI state or live query-parameter request.
- **PR:** Related to issue #40.

## M1 - Issue #29 (related to Issue #42)

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/restaurant.html`, `frontend/js/restaurant.js`, `frontend/js/api.js`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** Helped me modify the restaurant details page to display its ID, name, cuisine, and address; suggested HTML and JavaScript changes for the Browse Menu link and error handling; and helped debug file paths, duplicate JavaScript files, and API 404 responses. I adapted suggested code in this work.
- **Scope:** Restaurant details display, handling missing or unknown restaurant IDs, and preserving the selected restaurant ID in menu navigation.
- **Checks:** Manually confirmed that a valid restaurant displayed its name, cuisine, and address. In a later branch test run, 2 frontend tests and 9 router tests passed; the full suite reported 101 passed with 1 unrelated menu-path failure. Final unknown-ID and menu navigation verification was still pending in the recorded work.
- **PR:** Related to issues #29 and #42.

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
- **Use:** AI wrote the tests and helped explain them.
- **Checks:** Tests use temporary files and check valid requests, rejected inputs, missing resources, category rules, and preservation of stored records.

## M1 - Update endpoint test files

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/menu_item_update_endpoint_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.
- **Checks:** Tests use temporary files and check valid requests, rejected inputs, missing resources, category rules, and preservation of stored records.

## M1 - Issue #72
- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Files:** `app\tests\restaurant_router_test.py`, `app\services\restauraunt_service.py`
- **Label:** AI Assisted 
- **Tool:** Microsoft Co-Pilot
- **Use:** Helped explained and incorporate restaurant menu validaton.
- **Checks:** 199 passed, 1 warning in 1.69s
- **PR:** #99 https://github.com/frostbitcactus/COSC-310-Project/pull/99

## M1 - Scrum Records
- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/scrum-records.md`
- **Label:** AI-Assisted
- **Tool:** ChatGPT (OpenAI)
- **Use:** I gathered all the relevant information from our team's Discord messages and what I remembered from our weekly Saturday meetings. I used ChatGPT to help organize the information, draft the Scrum report, and improve its wording and formatting.
- **Scope:** Documented our sprint planning, team progress, blockers, dependencies, PR reviews, and retrospective using the information I collected.
- **Checks:** Reviewed the report against our Discord conversations to make sure the information was accurate and relevant. The report was prepared for teammate review.

## M2 - Issue #127 (Order schema tests)

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/order_schema_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.
- **Checks:** All 10 tests passed locally. They cover a valid order, the default `placed` status, malformed IDs, invalid dates and statuses, an empty item list, zero quantity, and negative prices.

## M2 - Issue #174 (Order repository tests)

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/order_repository_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.
- **Checks:** All 6 repository tests passed locally. They cover a missing file, saving and reopening an order, keeping existing orders, looking up known and unknown IDs, and rejecting a duplicate ID without changing the saved file.

## M1 - Menu item schema tests

- **Student:** David Ibie (@davidibie)
- **Files:** `app/tests/menu_item_schema_test.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Order backend assistance

- **Student:** David Ibie (@davidibie)
- **Files:** `app/schemas/order.py`, `app/schemas/order_item.py`, `app/repositories/order_repository.py`, `app/core/config.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Helped with models, saving orders, paths and code explanations.

## M2 - Issue #124
- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Files:** `app\services\menu_item_read_service.py`, `app\tests\conftest.py`
- **Label:** AI Assisted 
- **Tool:** Google Gemini
- **Use:** I asked Google Gemini to explain my team member's code for menu item reading and to make sure I'm not duplicating any code or logic mandated by Milestone 2. I also asked the AI why my team member organized their test suite in that particular manner, which I found interesting because there's less code duplication compared to my restaurant tests. Props to them.
- **Checks:** 232 passed, 1 warning in 1.67s
- **PR:** #204 https://github.com/frostbitcactus/COSC-310-Project/pull/204

## M2 - Issue #167

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/cart.html`, `frontend/js/cart.js`, `frontend/js/api.js`, `frontend/tests/cart-page.test.mjs`, `frontend/tests/cart-fixtures.mjs`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex, ChatGPT (OpenAI)
- **Use:** AI assisted with implementing and reviewing the cart page and frontend tests. I reviewed the code, ran the Python tests, and manually tested the cart page in my browser.
- **Scope:** Cart item display, quantities, unavailable items, backend-provided prices and totals, loading states, and empty/error handling.
- **Checks:** 388 Python tests passed, 1 existing warning. Manually confirmed the cart page loads, displays the signed-out message, and the Back to restaurants link works. JavaScript tests not run because Node.js is unavailable. Authenticated cart display still requires testing.
- **PR:** #225; related to issue #167.

## M2 - Issue #170

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/cart.html`, `frontend/js/cart.js`, `frontend/js/api.js`, `frontend/tests/cart-edit.test.mjs`
- **Label:** AI-ASSISTED

- **Tool:** GitHub Copilot, OpenAI Codex, ChatGPT (OpenAI)
- **Use:** AI assisted with implementing and reviewing cart editing controls, connecting them to backend endpoints, and creating frontend tests. I reviewed the implementation and ran the Python tests.
- **Scope:** Updating quantities, removing individual items, clearing the cart, displaying recalculated totals, input validation, and error handling.
- **Checks:** Earlier focused endpoint/documentation checks passed (10 tests). Later full Python suite: 388 passed, 1 warning. JavaScript tests were not run locally because Node.js was unavailable.
- **PR:** #228; related to issue #170.

## M2 - Issue #171

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/routes/cart_router.py`, `app/tests/test_cart_router.py`, `app/tests/test_cart_operations.py`, `frontend/js/api.js`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot, ChatGPT (OpenAI)
- **Use:** AI assisted with authenticated cart integration and automated tests. I reviewed the real login, cart editing, persistence, and backend-calculated totals.
- **Scope:** Verify that an authenticated customer can retrieve a menu item, add it to a cart, update quantities, persist changes, and retrieve current totals.
- **Checks:** Earlier targeted run: 11 passed; full suite: 304 passed. Later targeted run: 9 passed; full suite: 389 passed, 1 warning. Frontend JavaScript tests were not executed locally.
- **PR:** #229; related to issue #171.

## M2 - Issue #158

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/tests/test_cart_orderability_integration.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot, ChatGPT (OpenAI)
- **Use:** AI assisted with creating and reviewing integration tests for cart orderability. I reviewed the tests and verified their coverage.
- **Scope:** Reject unavailable items, mixed-restaurant additions, and deactivated customers while preserving existing cart data.
- **Checks:** 4 cart orderability integration tests passed. Full Python suite: 393 passed, 1 existing warning.

## M2 - Issue #169

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/cart_service.py`, `app/routes/cart_router.py`, `app/repositories/cart_repository.py`, `app/schemas/cart.py`, `app/tests/test_cart_operations.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex, ChatGPT (OpenAI)
- **Use:** AI assisted with implementing and reviewing the cart editing operations and generating additional regression tests. I reviewed the code and verified the behaviour using automated tests.
- **Scope:** Quantity updates, removing items, clearing carts, validation, persistence, and recalculating totals.
- **Checks:** 6 cart operations tests passed. Full Python suite: 364 passed, 1 existing warning. Verified that clearing the cart removes its restaurant association.
- **PR:** #226; related to issue #169.

## M2 - Issue #161

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/cart.py`, `app/repositories/cart_repository.py`, `app/tests/test_cart_repository.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** AI helped me understand how to structure the persistent cart repository, how one active cart per customer should work, and how to test persistence using temporary files. I reviewed the repository behaviour and verified the implementation through repository tests and the full test suite.
- **Checks:** 8 repository tests passed. Full suite: 252 passed, 1 dependency warning.

## M2 - Issue #162

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/cart_service.py`, `app/tests/test_cart_service.py`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI), Codex where applicable
- **Use:** AI assisted with implementing and reviewing cart validation rules and generating test cases. I reviewed the code, checked the business rules, and ran the tests locally.
- **Scope:** Adding items, repeated additions, quantity limits, unavailable items, inactive customers, mixed-restaurant rejection, and cart persistence.
- **Checks:** 14 cart service tests passed. Full Python suite: 267 passed, 1 existing dependency warning.

## M2 - Issue #125

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/cart.py`, `app/repositories/cart_repository.py`, `app/services/cart_service.py`, `app/tests/test_cart_retrieval_close.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped implement and test the active-cart retrieval and close-after-order operations.
- **Scope:** Retrieve an active customer cart and persist its closure after an order.
- **Checks:** 6 targeted retrieval and closure tests passed before integration.
- **PR:** #227; related to issue #125.

## M2 - Issue #126

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/cart_pricing.py`, `app/tests/test_cart_pricing.py`, `docs/Cart-Rules.md`
- **Label:** AI-ASSISTED
- **Tool:** ChatGPT (OpenAI)
- **Use:** ChatGPT helped review and revise the pricing implementation to match our team's float-based money and rounding rules, and generated updated pricing tests.
- **Scope:** Effective item prices, discounts, quantities, subtotal, tax, delivery fees, and total calculations.
- **Checks:** Full Python suite: 252 passed, 1 dependency warning.


## M2 - Issue #166

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/cart.py`, `app/services/cart_pricing.py`, `app/services/cart_response_service.py`, `app/services/menu_item_response.py`, `app/routes/cart_router.py`, `app/tests/test_cart_pricing.py`, `app/tests/test_cart_response_service.py`, `app/tests/test_cart_current_prices.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot, Codex (OpenAI), ChatGPT (OpenAI)
- **Use:** AI assisted with implementing the cart pricing calculations, generating authoritative cart responses, and creating test coverage. ChatGPT helped me review the implementation and verify the pricing and rounding behaviour. I inspected the code and ran the automated tests locally.
- **Scope:** Current menu prices, discounts, quantities, line totals, food subtotal, 12% tax, delivery fees, unavailable items, and backend-calculated totals.
- **Checks:** 3 cart response tests passed, 2 current-price integration tests passed, and 8 pricing tests passed. Full suite: 351 passed, 1 existing dependency warning.
- **PR:** #224; related to issue #166.


## M2 - Issue #163

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/routes/cart_router.py`, `app/main.py`, `app/tests/test_cart_router.py`, `app/tests/test_cart_api_validation.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex, ChatGPT (OpenAI)
- **Use:** AI was used to help generate and review the cart endpoint implementation and tests. ChatGPT also generated additional tests for empty cart retrieval, unavailable items, and rejecting mixed restaurants. I added the tests, reviewed the behavior, and ran the automated test suite.
- **Scope:** Authenticated cart retrieval and item additions, quantity validation, menu-item availability, mixed-restaurant rejection, HTTP error responses, and preserving cart data after rejected requests.
- **Checks:** 7 cart router tests passed, 12 API validation tests passed. Full suite: 341 passed, 1 existing Starlette dependency warning.
- **PR:** #223; related to issue #163.

## M2 - Issue #124
- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Files:** `app\services\menu_item_read_service.py`, `app\tests\conftest.py`
- **Label:** AI Assisted 
- **Tool:** Google Gemini
- **Use:** I asked Google Gemini to explain my team member's code for menu item reading and to make sure I'm not duplicating any code or logic mandated by Milestone 2. I also asked the AI why my team member organized their test suite in that particular manner, which I found interesting because there's less code duplication compared to my restaurant tests. Props to them.
- **Checks:** 232 passed, 1 warning in 1.67s
- **PR:** #204 https://github.com/frostbitcactus/COSC-310-Project/pull/204


## M2 - Issue #164

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/js/api.js`, `frontend/js/menu.js`, `frontend/js/menu-item.js`, `frontend/menu.html`, `frontend/menu-item.html`, `frontend/styles.css`, `frontend/tests/cart-controls.test.mjs`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex, ChatGPT (OpenAI)
- **Use:** AI helped generate and review the add-to-cart controls and frontend tests. I reviewed the implementation, ran the Python tests, and manually tested the menu and individual item pages.
- **Scope:** Add-to-cart buttons, quantity selection, availability checks, authentication requirements, and API feedback.
- **Checks:** Python suite: 385 passed, 1 existing warning. Manual browser checks: menu and item pages display correctly, controls appear, and signed-out customers cannot add items. JavaScript tests not run because Node.js is unavailable. Authenticated add-to-cart flow remains unverified.
- **PR:** #222; related to issue #164.

## M2 - Issue #175 tests

- **Student:** David Ibie (@davidibie)
- **Files:** app/tests/order_snapshot_test.py
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Issue #176 tests

- **Student:** David Ibie (@davidibie)
- **Files:** app/tests/checkout_service_test.py, app/tests/order_flow_fixtures.py
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Issue #177 tests

- **Student:** David Ibie (@davidibie)
- **Files:** app/tests/order_repository_test.py, app/tests/checkout_endpoint_test.py
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Issue #181 tests

- **Student:** David Ibie (@davidibie)
- **Files:** app/tests/order_router_test.py
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Issue #179 tests

- **Student:** David Ibie (@davidibie)
- **Files:** app/tests/order_workflow_test.py
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Cart checkout integration follow-up

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `app/tests/order_workflow_test.py`
- **Use:** AI wrote the full API workflow test.

## M2 - Issue #183 tests

- **Student:** David Ibie (@davidibie)
- **Files:** frontend/tests/order-history.test.mjs
## M2 - Issue #182 tests

- **Student:** David Ibie (@davidibie)
- **Files:** frontend/tests/order-confirmation.test.mjs
## M2 - Issue #178 tests

- **Student:** David Ibie (@davidibie)
- **Files:** frontend/tests/checkout.test.mjs
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Order frontend

- **Student:** David Ibie (@davidibie)
- **Files:** `frontend/checkout.html`, `frontend/js/checkout.js`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the pages and JavaScript.

## M2 - Issue #182 tests

- **Student:** David Ibie (@davidibie)
- **Files:** frontend/tests/order-confirmation.test.mjs
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.

## M2 - Issue #183 tests

- **Student:** David Ibie (@davidibie)
- **Files:** frontend/tests/order-history.test.mjs
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the tests and helped explain them.
- **Files:** `frontend/order-history.html`, `frontend/js/order-history.js`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the pages and JavaScript.
- **Files:** `frontend/order-confirmation.html`, `frontend/js/order-confirmation.js`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the pages and JavaScript.
- **Files:** `frontend/checkout.html`, `frontend/js/checkout.js`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the pages and JavaScript.

## M2 - Cart checkout integration follow-up

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `frontend/cart.html`, `frontend/js/cart.js`, `frontend/tests/cart-checkout.test.mjs`
- **Use:** AI added checkout navigation and its tests.


## M3 - P2 backend order lifecycle (2026-12-03)

- **Student:** David Ibie (@davidibie)
- **Issue/PR:** Tasks #275-#279; PR #280.
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** Codex drafted the lifecycle implementation and edits to the existing backend files from David's requirements.
- **Files:** `app/repositories/order_repository.py`, `app/routes/order_router.py`, `app/schemas/order.py`, `app/services/order_service.py`, `app/services/order_status.py`.

## M3 - P2 tests (2026-12-03)

- **Student:** David Ibie (@davidibie)
- **Issue/PR:** Tasks #275-#279; PR #280.
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the lifecycle and terminal-order tests.
- **Files:** `app/tests/openapi_documentation_test.py`, `app/tests/order_lifecycle_test.py`, `frontend/tests/order-lifecycle.test.mjs`.
- **Validation:** Results are recorded in docs/milestone3/P2-validation.md. Final release checks remain separate.

## M3 - P2 frontend (2026-12-03)

- **Student:** David Ibie (@davidibie)
- **Issue/PR:** Tasks #275-#279; PR #280.
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the order queue, status and cancellation UI changes.
- **Files:** `frontend/js/order-actions.js`, `frontend/js/order-confirmation.js`, `frontend/js/order-history.js`, `frontend/js/order-queue.js`, `frontend/order-confirmation.html`, `frontend/order-history.html`, `frontend/order-queue.html`, `frontend/restaurant_manager_interface.html`.

## M3 - P2 documentation and completion preparation (2026-12-03)

- **Student:** David Ibie (@davidibie)
- **Issue/PR:** Tasks #275-#279; PR #280.
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** README.md, docs/CHANGELOG.md, scrum/interface_agreement.md, docs/milestone3/P2-* and scrum/scrum-records.md.
- **Use:** Codex checked the repository, Canvas requirements and Discord records, then drafted the documentation, handoff and review notes.
- **Publication:** PR #280 is merged. Review posts are linked in P2-review-notes.md. No final release validation is claimed.

## M3 - Issue #256

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/core/exception_handlers.py`, `app/main.py`, `app/routes/auth_router.py`, `app/tests/auth_router_test.py`, `scrum/interface_agreement.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** AI helped centralize authentication error responses, add regression tests and document the refactor.

## M3 - Delivery Management Epic and User Story and API Contract

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-ASSISTED
- **Tool:** Microsoft Co-Pilot
- **Files:** `scrum\api_contract.md`
- **Use:** I asked what kind of endpoints and schemas that I might need for the delivery managament . I also asked on what should be the acceptance criteria for the Epic and User story.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Test for Delivery Repository

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-ASSISTED
- **Tool:** Microsoft Co-Pilot
- **Files:** `app\tests\delivery_repository_test.py`
- **Use:** I asked what one failure case should be implemented.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Test for Delivery Service

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-GENERATED
- **Tool:** Microsoft Co-Pilot
- **Files:** `app\tests\delivery_service_test.py`
- **Use:** The real OrderService is not implemeted yet at this time by my teammate. I am not quite keen on wasting time writing test for a test that might break.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Delivery Service

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Assisted
- **Tool:** Microsoft Co-Pilot
- **Files:** `app\services\delivery_service.py`
- **Use:** The real OrderService is not implemeted yet at this time by my teammate. I asked AI on to implement the FakeOrderService according to worksplit, and what potential bugs that the delivery service might generate because I am writing the code in isolation.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Delivery Router

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Assisted
- **Tool:** ChatGPT
- **Files:** `app\services\delivery_service.py`, `app\routes\auth_router.py`, 
- **Use:** The real OrderService is not implemeted yet at this time by my teammate. I asked AI on to implement the FakeOrderService according to worksplit, and what potential bugs that the delivery service might generate because I am writing the code in isolation. I also aksed what to use in auth_router to get the restaurant manager 
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267


## M3 - Test for Delivery Router

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Generated
- **Tool:** ChatGPT
- **Files:** `app\tests\delivery_router_test.py`, 
- **Use:** The real OrderService is not implemeted yet at this time by my teammate. I asked AI on to implement the FakeOrderService according to worksplit, and what potential bugs that the delivery service might generate because I am writing the code in isolation. I asked AI to generate the test for delivery router. I only done this because I don't want to write test that will break because OrderService is not implemnted yet. I am not repeating the same mistake for M2.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Delivery FrontEnd

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Assisted
- **Tool:** ChatGPT
- **Files:** `app\tests\delivery_router_test.py`,  `app\repositories\user_repository.py`, `app\routes\delivery_router.py`,
`app\schemas\delivery.py`, `app\services\delivery_service.py`, `app\tests\deliver_service_test.py`, `app\tests\delivery_router_test.py`,`frontend\js\delivery-management.js`
- **Use:** I encountered a bug that I could not fix, and one change leads to another bug eventually I gave up and askeded AI to help me trace the bug.
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Delivery Service Update to Incoporate the real OrderService

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Assisted
- **Tool:** ChatGPT
- **Files:** `app\services\delivery_service.py`, `app\tests\openapi_documentation_test.py`,`app\tests\deliver_service_test.py`, `app\services\order_service.py` 
- **Use:** The real OrderService is now implemented and I have to incoporate it, and I asked AI to help me incoporate the real OrderService. I already made a wrapper in preparation, but I am just struggling to fix the Delievry Service test I made before. I asked AI to help me trace it. 
- **Issue #266:** https://github.com/frostbitcactus/COSC-310-Project/issues/266
- **Pull Request #267:** https://github.com/frostbitcactus/COSC-310-Project/pull/267

## M3 - Issue #254

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/compose.yaml`, `docs/milestone3/Dockerfile.backend`, `app/core/data_initialization.py`, `app/tests/data_initialization_test.py`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through persistent Compose startup and check initialization, restart and saved-data behavior.
## M3 - Issue #257

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/tests/auth_router_test.py`, `app/routes/driver_router.py`, `scrum/interface_agreement.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through the endpoint permission checks and the admin driver-list access fix.

## M3 - Issue #260

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/release-images.md`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me check the exported images, uploaded file checksums and release handoff details.

## M3 - Issue #255

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/demo-data/*.json`, `docs/milestone3/Dockerfile.backend`, `app/tests/demo_data_test.py`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me prepare the demo dataset and check account access, stored relationships and report values.

## M3 - Issue #307

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/delivery_service.py`, `app/routes/delivery_router.py`, `app/tests/delivery_router_test.py`, `app/tests/auth_router_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me trace the saved delivery address and verify profile changes and older orders with regression tests.

## M3 - Issue #251

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/routes/auth_router.py`, `app/tests/auth_router_test.py`, `scrum/interface_agreement.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI Codex
- **Use:** AI helped implement the shared role dependency, add authentication tests and document the interface.


## M3 - Issue #270

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/menu_item.py`, `app/schemas/menu_item_update.py`, `app/tests/menu_item_schema_test.py`, `app/tests/menu_item_update_schema_test.py`, `app/tests/menu_item_update_endpoint_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through the picture-path serialization fix and its regression test coverage.
## M3 - Issue #253

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/Dockerfile.frontend`, `docs/milestone3/nginx.conf`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through the frontend Docker and reverse-proxy setup and clarify the run instructions.


## M3 - Issue #250

- **Student:** Kamso Dozie (@xokado)
- **Files:** `.github/pull_request_template.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me refine the PR template wording and check task links and review requirements.
## M3 - Issue #252

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/Dockerfile.backend`, `.dockerignore`, `.gitattributes`, `requirements.txt`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through the backend Docker setup, dependency-file encoding and build/test documentation.

## M3 - Scrum Records

- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Label:** AI-Assisted
- **Tool:** ChatGPT
- **Files:** `scrum\scrum-records.md`
- **Use:** I used ChatGPT to assist with scrum records based on discord calls
- **Pull Request #305:** https://github.com/frostbitcactus/COSC-310-Project/pull/305
## M3 - Issue #258

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/tests/order_workflow_test.py`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me work through the address-history scenario and check the API test coverage.

## M3 - Issue #259

- **Student:** Kamso Dozie (@xokado)
- **Files:** `docs/milestone3/README.md`, `README.md`
- **Label:** AI-ASSISTED
- **Tool:** OpenAI
- **Use:** Helped me check the Docker workflows and organize the deployment steps, test evidence and remaining release requirements.

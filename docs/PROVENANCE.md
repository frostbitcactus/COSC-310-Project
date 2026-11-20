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

## M2 - Issue 161
- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/cart.py`, `app/repositories/cart_repository.py`, `app/tests/test_cart_repository.py`
- **Label:** AI-Assisted
- **Tool:** ChatGPT (OpenAI)
- **Use:** AI helped me understand how to structure the persistent cart repository, how one active cart per customer should work, and how to test persistence using temporary files. I reviewed the repository behaviour and verified the implementation through repository tests and the full test suite.
- **Checks:** 5 cart repository tests passed. Full suite: 232 passed.

## M2 - Issue 162

- **Student:** Kamso Dozie
- **Files:** `app/services/cart_service.py`, `app/tests/test_cart_service.py`
- **Label:** AI-Assisted
- **Tool:** ChatGPT (OpenAI)
- **Use:** AI helped explain how to separate cart add business rules from persistence and how to use test doubles for the unfinished customer and orderable-item interfaces. I reviewed the implementation and verified the repeated-add, quantity, restaurant, item, and active-customer behaviour through service tests.
- **Checks:** 18 targeted cart repository/service tests passed. Full suite: 245 passed, 1 existing dependency warning.

## M2 - Issue #126

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/services/cart_pricing.py`, `app/tests/test_cart_pricing.py`, `docs/p3-pricing-improvement.md`
- **Label:** AI-Assisted
- **Tool:** ChatGPT (OpenAI)
- **Use:** AI helped me understand how to separate cart pricing logic from persistence, how to use `Decimal` for monetary calculations, and how to structure the reusable pricing functions and tests. I reviewed the implementation, made sure it followed our agreed 12% tax and pricing rules, and verified the calculations and behaviour through testing.
- **Checks:** 8 cart pricing tests passed. Full suite: 235 passed, 1 dependency warning.

## M2 - Issue #124
- **Student:** Patrik Dela Cruz (@JPatrikDC)
- **Files:** `app\services\menu_item_read_service.py`, `app\tests\conftest.py`
- **Label:** AI Assisted 
- **Tool:** Google Gemini
- **Use:** I asked Google Gemini to explain my team member's code for menu item reading and to make sure I'm not duplicating any code or logic mandated by Milestone 2. I also asked the AI why my team member organized their test suite in that particular manner, which I found interesting because there's less code duplication compared to my restaurant tests. Props to them.
- **Checks:** 232 passed, 1 warning in 1.67s
- **PR:** #204 https://github.com/frostbitcactus/COSC-310-Project/pull/204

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

## M2 - Checkout backend implementation

- **Student:** David Ibie (@davidibie)
- **Files:** `app/services/order_snapshot.py`, `app/services/checkout_service.py`, `app/routes/order_router.py`, `app/main.py`
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Use:** AI wrote the checkout code and connected the routes.

## M2 - Issue #163

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/routes/cart_router.py`, `app/main.py`, `app/core/config.py`, `app/schemas/cart.py`, `app/repositories/cart_repository.py`, `app/services/cart_service.py`, `app/tests/test_cart_router.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped explain FastAPI router structure, authenticated request headers, repository integration, response models, and endpoint test setup.
- **Scope:** Add cart retrieval and add-item endpoints with anonymous request rejection and orderable-item validation.
- **Checks:** 4 focused cart endpoint tests passed. Full suite: 231 passed, 1 existing dependency warning.

## M2 - Issue #169

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/repositories/cart_repository.py`, `app/services/cart_service.py`, `app/routes/cart_router.py`, `app/schemas/cart.py`, `app/tests/test_cart_operations.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped implement customer-scoped quantity changes, zero-quantity removal, explicit removal, cart clearing, and persistence/error tests.
- **Scope:** Add cart quantity, remove, and clear operations.
- **Checks:** 4 focused operation tests and the OpenAPI documentation test passed. Full suite: 235 passed, 1 existing dependency warning.

## M2 - Issue #167

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/cart.html`, `frontend/js/cart.js`, `frontend/js/api.js`, `frontend/styles.css`, `frontend/tests/cart-page.test.mjs`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped add a cart page that renders backend quantities and totals and handles loading, empty, unavailable-item, signed-out, and error states.
- **Scope:** Build the customer cart page.
- **Checks:** Full suite: 227 passed, 1 existing dependency warning. Node.js is not available in the current environment, so Node tests could not be executed.

## M2 - Issue #170

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/cart.html`, `frontend/js/cart.js`, `frontend/js/api.js`, `frontend/styles.css`, `frontend/tests/cart-page.test.mjs`, `app/routes/cart_router.py`, `app/schemas/cart.py`, `app/services/cart_response_service.py`, `app/services/cart_pricing.py`, `app/tests/test_cart_router.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped connect cart editing controls to backend quantity, remove, and clear endpoints, refresh the authoritative response, and cover error/empty states.
- **Scope:** Add cart editing controls that update from backend responses and report rejected changes.
- **Checks:** 10 focused Python endpoint/documentation tests passed. Full suite: 235 passed, 1 existing dependency warning. Node.js is not available in the current environment, so frontend tests could not be executed.

## M2 - Issue #171

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/routes/cart_router.py`, `app/tests/test_cart_router.py`, `app/tests/test_cart_operations.py`, `frontend/js/api.js`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped replace the client-supplied customer email with bearer-token authentication and add a real sign-in, cart-edit, and persistence integration test.
- **Scope:** Verify that an authenticated customer's cart can be built from real menu data, edited, persisted, and reopened with backend-calculated totals.
- **Checks:** `python -m pytest app/tests/test_cart_router.py app/tests/test_cart_operations.py app/tests/openapi_documentation_test.py -q` — 11 passed. `python -m pytest -q` — 304 passed, 1 dependency warning. Node.js is not available in the current environment, so frontend tests could not be executed.

## M2 - Issue #164

- **Student:** Kamso Dozie (@xokado)
- **Files:** `frontend/menu.html`, `frontend/menu-item.html`, `frontend/js/api.js`, `frontend/js/menu.js`, `frontend/js/menu-item.js`, `frontend/styles.css`, `frontend/tests/cart-controls.test.mjs`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped add signed-in cart request controls, unavailable and signed-out states, quantity validation, error feedback, and frontend tests.
- **Scope:** Add add-to-cart controls to existing menu and item detail pages.
- **Checks:** 227 Python tests passed, 1 existing dependency warning. Node.js is not available in the current environment, so Node tests could not be executed.

## M2 - Issue #166

- **Student:** Kamso Dozie (@xokado)
- **Files:** `app/schemas/cart.py`, `app/services/cart_pricing.py`, `app/services/cart_response_service.py`, `app/tests/test_cart_pricing.py`, `app/tests/test_cart_response_service.py`
- **Label:** AI-ASSISTED
- **Tool:** GitHub Copilot
- **Use:** AI helped separate pricing arithmetic from persistence, build authoritative cart response lines, and test rounding, tax, delivery, empty, unavailable, and missing items.
- **Scope:** Return cart lines and totals from the backend using effective prices and restaurant delivery fees.
- **Checks:** 6 focused pricing and cart response tests passed. Full suite: 233 passed, 1 existing dependency warning.

## P3 follow-up â€” #161

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Kept close-after-order alongside atomic file replacement and strict stored quantities.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #162

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Serialized the full add operation across repository instances; retained email identity and checkout lifecycle.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #163

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Uses P1 email-based bearer authentication; rejects spoofed headers and coerced quantities before storage changes.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #126

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Kept calculate_subtotal(item dictionaries) and calculate_total(subtotal, delivery_fee), as used by P4.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #166

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Reused P4-compatible pricing interfaces and added a real endpoint test for changed prices, rounding and availability.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #169

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Connected strict quantity edits, remove and clear to real authentication and authoritative totals; tested a second active customer.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #164

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Uses P1 session helpers and bearer requests instead of a client email header. Repeated menu adds remain enabled.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #167

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Connected the cart page to real bearer requests and P1 sign-in screens; exported page loading for behavior tests.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #170

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Retained authenticated cart dependencies and added real event-handler tests with a DOM fixture that clears replaced children.
- **Checks:** See the current PR description for commands and measured results.

## P3 follow-up — #171

- **Label:** AI-assisted
- **Tool:** Codex (OpenAI), Git, Python/pytest and Node.js where applicable.
- **Use:** Assisted with auditing, implementation fixes and test coverage. Uses real P1 email login, real menu reads, cart edits and reopening file storage; retains earlier backend and frontend fixes.
- **Checks:** See the current PR description for commands and measured results.

## M2 - Cart checkout integration follow-up

- **Student:** David Ibie (@davidibie)
- **Label:** AI-GENERATED
- **Tool:** OpenAI Codex
- **Files:** `app/tests/order_workflow_test.py`
- **Use:** AI wrote the full API workflow test.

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

# PAKD Lunch — Milestone 2 Decision Receipts

**Course:** COSC 310 — Software Engineering

Each team member made one design improvement to the existing code in M2. Each receipt records the problem, the change, the alternative, the trade-off and the evidence.

## Ammaar (@frostbitcactus): One menu item component

My improvement was combining the separate menu item read and write stacks, which used different validation and errors on the same `menu_items.json`. In PR #243, I replaced them with one `MenuItemRepository`, `MenuItemService` and router that share one set of rules. The alternative was copying the write checks into the read side, which could drift apart again. The benefit is one definition of a valid menu item; the trade-off is a larger single component. Patrik and David approved it, and it's merged. `test_reads_reject_the_same_bad_storage_as_writes` in `app/tests/menu_item_repository_test.py` checks the shared rules. The recorded test run was 359 passed with one warning.

## Kamso (@xokado): Restaurant filtering in the backend

Kamso's improvement was moving restaurant search and filtering from the frontend to the backend. Before, the frontend loaded every restaurant and filtered the list in JavaScript, duplicating the filtering rules the backend already had. In PR #200, the frontend sends the name and cuisine as query parameters to `GET /restaurants`, so the service layer applies the filters, and a short delay between searches avoids unnecessary requests. The alternative was keeping both copies of the filtering logic, which could give different results. The benefit is one consistent set of filtering rules in the backend; the trade-off is a server request for each search. Patrik and Ammaar approved the PR, and it's merged. Existing tests in `app/tests/test_restaurant_search_filter.py`, such as `test_search_name_and_cuisine_together`, cover the backend filtering. The recorded test run was 227 passed.

## Patrik (@JPatrikDC): Shared manager authorization checks

My design improvement removed repeated authorization checks in `restaurant_manager_permission_service.py`. Before, both methods separately checked whether the user existed, was active and had the restaurant manager role. In PR #245, I moved these checks into `_require_active_manager()`, while keeping the creation and ownership rules in their respective methods. The alternative was keeping both copies. This gives us one place to maintain the shared rules, with the small cost of another method call. David approved the PR, and it's merged. Tests in `app/tests/restaurant_manager_permission_service_test.py`, such as `test_authorize_create_restaurant_inactive`, `test_authorize_update_restaurant_wrong_role` and `test_authorize_update_restaurant_not_owner`, check that the allowed and rejected operations behave the same. The recorded test run was 503 passed with one warning.

## David (@davidibie): One menu item discount calculation

My improvement was removing duplicated menu item discount calculations. Before, the read and write services calculated discounts separately. In PR #198, issue #117, I moved that into `to_menu_item_reading()` in `app/services/menu_item_response.py` so creating, updating and reading items use the same calculation. The alternative was keeping both copies, which could become inconsistent. The benefit is one place to maintain pricing, with the trade-off that both services depend on that helper. Kamso and Patrik approved the PR, and it's merged. The test `test_create_update_and_read_return_consistent_prices` in `app/tests/menu_item_update_endpoint_test.py` checks consistency across those requests. The recorded test run was 227 passed with one warning.

# David's presentation preparation

Target about 2 minutes, in your own words. This is a rehearsal outline, not a script to read. The final team slides are coordinated by P4; their PDF is due Monday Dec 7 at 10 a.m. There is no live app demo. Do not say unmerged local work is part of the submitted release.

## Technical contribution (about 55 seconds)

Show the order state flow and one short service snippet. After the P2 PR merges, replace this pending reference with its actual URL/assessed commit.

- Customers place orders; managers accept, prepare and mark them ready. Delivery integration controls the final delivery steps.
- OrderService checks role, ownership and current state before persistence. Customers can cancel their own placed orders; manager/admin cancellation is allowed at placed/accepted. Invalid transitions return 409.
- OrderRepository retains the original purchase details and updates status/timestamp safely. The same-process lock spans load/check/write; atomic replacement protects one file. This does not make order and delivery updates a cross-file transaction.
- Evidence: app/tests/order_lifecycle_test.py::test_status_update_preserves_all_purchase_and_internal_fields and ::test_delivered_order_stays_readable_and_rejects_api_cancellation. Use final release test results, not a local result presented as a release check.

## Required M2 architectural decision (about 55 seconds)

Use https://github.com/frostbitcactus/COSC-310-Project/pull/198 and commit 6aedcf0accf38e2635ef406d6112ee68411e84a0 as the before/after evidence.

- Before: menu_item_read_service.py and menu_item_write_service.py each calculated discounts while building responses.
- Decision: move the repeated calculation/response conversion into menu_item_response.py::to_menu_item_reading so both paths use it.
- Benefit: a change to the response calculation can be made in one place, reducing disagreement between reads and writes.
- Alternative: leave a copy in each service. That avoids an extra helper import but requires keeping both copies synchronized.
- Cost: callers share a dependency, so a mistake in the helper can affect several operations. Shared behaviour needs regression tests.
- Later integration: the combined menu service calls to_menu_item_reading; cart_pricing.effective_price calls effective_menu_price from the same module. Do not claim those later changes were all in PR #198. Its original implementation used round; Decimal/quantize was added later.

## Questions to practise (about 10 seconds of transition, answers for Q&A)

- Why service checks when routes already authenticate? Authentication identifies the account; service checks protect business rules and resource ownership across every caller.
- Why keep a snapshot? Later menu/profile changes must not rewrite a completed purchase.
- Why not mark delivered through public PATCH? Delivery must have a valid driver and matching delivery state; P3 coordinates those writes.
- Why is compensation not a database transaction? A second file write or the recovery write can fail independently.
- Why a shared discount helper? Consistent results and one place to maintain; demonstrate the real before/after diff.

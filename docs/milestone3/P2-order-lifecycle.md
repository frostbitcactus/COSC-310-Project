# M3 P2 order lifecycle — local implementation

Prepared 2026-12-03 for David Ibie. Branch: `codex/m3-order-lifecycle`.
The official Canvas M3 assignment was checked on 2026-12-03: https://canvas.ubc.ca/courses/196634/assignments/2501642. This local implementation covers the proposed P2 scope (retrieval, lifecycle, cancellation, ownership, persistence and queue). The exact state names and cancellation windows are team policy choices from the work split, not values mandated by this Canvas page. Integration with the final P1/P3/P4 branches and final release verification remain pending. No complete-release result is claimed.

## Behaviour

Orders advance through `placed -> accepted -> preparing -> ready_for_pickup -> out_for_delivery -> delivered`.
Old M2 `confirmed` records can still be read and treated as accepted. New transitions cannot write `confirmed`.
An owning customer can cancel only while placed. The owning restaurant manager or an admin can cancel placed/accepted orders. Delivered and cancelled are terminal. Invalid state changes return 409 and preserve storage.

| Endpoint | Purpose | Access |
| --- | --- | --- |
| GET /orders | Own order history | Customer |
| GET /orders/{order_id} | Saved order | Owning customer/restaurant manager; admin |
| PATCH /orders/{order_id}/status | Accept, prepare or mark ready | Owning manager; admin |
| POST /orders/{order_id}/cancel | Cancel within allowed window; no body | Owning customer/manager; admin |
| GET /restaurants/{restaurant_id}/orders | Restaurant queue | Owning manager; admin |
| GET /admin/orders | All orders | Admin |

PATCH body example: `{"order_status":"accepted"}`. Unknown fields are rejected. Missing/invalid authentication returns 401, wrong role/ownership 403, unknown resource 404, invalid transition 409, invalid input 422 and a failed status write 503.

## Trace and design improvement

A PATCH request goes through `app/routes/order_router.py::update_order_status` -> `OrderService.transition` -> `_transition` -> `order_status.can_transition` -> `OrderRepository.replace_order` -> the configured orders JSON file.
Authentication still comes from `auth_router.get_current_user`; the service checks active account, role and ownership again before changing state.

Before: order retrieval/ownership filtering lived directly in the router, and the repository could only append orders.
After: `OrderService` owns retrieval permissions and state changes; `order_status.py` holds shared transition rules; the router maps domain failures to HTTP. The repository handles file operations.
Alternative: put state rules in each route and delivery method. Central rules avoid inconsistent transitions and allow isolated tests. Cost: an extra service/adapter and dependency wiring.

Updates retain `cart_id` and unrecognised stored snapshot fields. Prices, item names/quantities and customer/restaurant links are not recalculated during status updates. `status_updated_at` is saved in UTC; old orders default it to null.
A reentrant process-local lock spans read/check/write, and a temporary file replaces the JSON only after successful serialization. This prevents conflicting threads in one process and partial replacement of one file. It is not a database transaction, a cross-process lock or an atomic order-plus-delivery update. Use a single application worker until shared storage locking is implemented.

## P3 delivery handoff

Construct `DeliveryService(delivery_repository, driver_repository, OrderService(order_repository).for_delivery())` with the appropriate restaurant repository if also using restaurant listings.
The adapter provides `get_by_id(order_id)`, `transition(order_id, new_status, actor)` and `restore_after_failure(previous, expected, actor)`.
`actor` is the authenticated active manager/admin (`UserReading`); restaurant managers must own the order's restaurant. Drivers remain delivery records, not a new login role in this proposal.
Only this adapter permits ready_for_pickup -> out_for_delivery -> delivered. Public PATCH cannot bypass it.
Before a delivery status operation, retain the previous order. If the second file write fails after the order changed, P3 must call `restore_after_failure(previous, updated_order, actor)` and handle recovery failure. The method refuses stale compensation or changes to purchased fields. P3's currently inspected draft does not call it; a simulated failure reproduced mismatched order/delivery statuses. Do not claim full recovery until P3 integrates and tests this.

## Frontend

`/app/order-queue.html` gives managers their own queue and admins all orders, with only allowed next-state/cancel actions. It is linked from the manager page.
Customer history and confirmation show cancel buttons only for placed orders. Successful actions display the backend response; failed requests remain retryable. These pages refresh every 15 seconds while visible. Backend validation remains authoritative if a button becomes stale.

## Verification

Run from the repository root:

```bash
python -m pytest -q -p no:cacheprovider
node --test frontend/tests/*.test.mjs
```

The lifecycle tests cover the transition matrix, ownership, cancellation windows, legacy statuses, terminal states, same-process concurrency, restart persistence, snapshot retention, write failure, recovery and real login/cart/checkout/API integration. Frontend tests cover cancellation, manager progress, denied access and failed requests. See `P2-review-notes.md` for separate branch review results. The final local run passed 906 Python tests and 93 frontend tests. See `P2-validation.md`. Release evidence must be rerun after the team merges.

Manual demo: create a customer order; open the owning manager queue; accept/prepare/mark ready; verify customer status refresh; try a skipped state in /docs (409); try another manager (403); cancel a separate placed order; restart and verify saved status. Delivery HTTP routes, reports and Docker are teammates' integrations and are not claimed complete here.

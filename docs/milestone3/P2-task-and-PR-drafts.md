# P2 task records and PR draft - not published

No M3 P2 issue numbers are assigned in this document. Do not invent Closes links. Before opening the PR, create/link actual implementation task records under an order-lifecycle story/epic and add them to the M3 board. All tasks below are implemented locally; none is claimed merged or reviewed.

| Proposed task | Acceptance criteria | Evidence |
| --- | --- | --- |
| Define order lifecycle policy | All allowed/invalid transitions and actor rules covered; terminal states fixed; old confirmed records readable | order_status.py; public/delivery transition-matrix tests |
| Refactor order access and persistence | Ownership/filtering in OrderService; status writes preserve snapshots/cart_id; failures keep existing file; same-process updates serialized | order_service.py; order_repository.py; preservation/failure/concurrency tests |
| Expose order management routes | Customer/own manager/admin access enforced; status/cancel/queue endpoints return documented 401/403/404/409/422/503 outcomes | order_router.py; lifecycle API and OpenAPI tests |
| Connect manager/customer UI | Manager progresses allowed states; customer cancels only eligible orders; backend errors remain retryable; status refresh | order-queue.js; order-actions.js; order-lifecycle.test.mjs |
| Validate integrated cancellation and document handoff | Real login/cart/checkout crosses order subsystem; terminal cancellation rejected and history retained; delivery contract and limitations documented | order_lifecycle_test.py and P2 implementation/validation notes |

## PR title

[M3][P2] Add order lifecycle, cancellation and manager queue

## What changed

Orders can now progress through manager-controlled states and eligible orders can be cancelled. OrderService centralizes access/ownership and transition rules; repository replacement keeps saved purchase details and internal cart links. The manager queue and customer history/confirmation use the backend status and show allowed actions.

## Related issue

Pending real P2 task IDs. Add Closes links only for completed implementation tasks. Reference the parent story and prerequisites separately. P3 #267 depends on the order adapter; P1 #263 supplies shared role helpers; P4 snapshot/schema integration is still pending. Do not mark the whole M3 epic complete.

## Checks

Use the actual latest results in P2-validation.md and attach the command output from the final run. Include isolated Python/frontend checks and the integration scope. Docker/browser/final release checks remain separate until performed. The P3 delivery-failure gap is not fixed by this P2 PR alone.

## Before merging

Request two other teammates as reviewers. Patrik should check the delivery interface; Ammaar should check snapshot/schema preservation. Coordinate any P1 authentication-helper adoption without weakening service ownership checks. Verify shared-file conflicts against their final branches, and rerun the combined workflow before release. This draft is not a published PR.

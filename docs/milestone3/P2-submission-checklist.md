# P2 submission work

Updated 2026-12-04.

Completed:
- P2 lifecycle implementation: PR #280 merged; tasks #275–#279 closed.
- Peer Evaluation II submitted privately on Canvas (December 3, 9:59 p.m.).
- David's contribution statement entered in the shared Milestone 3 submission document; the agreed 25% was retained.
- Reviewed the checkout snapshot/refactor/recovery and reports branches. Rechecked delivery commit 3432577: 999 Python and 94 frontend tests passed. Targeted HTTP probes confirmed failed delivery saves restore orders, but admin access, saved delivery-address usage and explicit persistence-error responses still need fixing on #267.

Navigation/provenance follow-up:
- Shared customer/manager navigation replaces disconnected headers on thirteen workflow pages, including the order queue, cart, checkout and history.
- Customer links lead to cart, order history and profile; manager/admin links lead to the queue, menu management and delivery. Backend authorization is unchanged.
- The delivery link requires PR #267 to be merged before release. Reports remain P4's separate integration work.
- David's provenance now links #280 and distinguishes backend assistance, generated frontend/tests and generated documentation while describing the actual AI contribution.
- Validation: python -m pytest app/tests -q --tb=short -p no:cacheprovider: 940 passed (one existing dependency warning); node --test frontend/tests/*.test.mjs: 98 passed. Navigation was previewed in a real browser and its Menu link was followed successfully. Role visibility, current-page marking and logout delegation are covered by the navigation tests. This is not final combined-release/Docker evidence.

Remaining group dependencies:
- Resolve #267's open findings, integrate the remaining checkout/snapshot/history/reports PRs, and lift #264's explicit hold when ready.
- Rerun combined regression, real UI workflows, safe failure/restart checks and clean-image Docker assessment on the final commit.
- Build/export and upload the final frontend/backend images. Add working image download links, the assessed commit SHA and verified release/tag to the submission PDF.
- Complete the other contribution statements, final scrum/board updates and submit the team PDF on Canvas before December 4 at 11:59 p.m.
- Slides PDF is due Monday December 7 at 10 a.m.; prepare equal speaking time and the required M2 design explanation. Do not replace it with the new M3 refactor.

Contribution statement in the submission document:
"I worked on the order lifecycle and cancellation flow, including OrderService, shared status rules, safe order updates, the manager order queue and customer cancellation controls. I added tests for permissions, invalid transitions and failed writes, reviewed teammates’ PRs, and checked the order-to-delivery integration."

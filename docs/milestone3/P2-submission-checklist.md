# P2 submission work

Updated 2026-12-04.

Completed:
- P2 lifecycle implementation: PR #280 merged; tasks #275–#279 closed.
- Peer Evaluation II submitted privately on Canvas (December 3, 9:59 p.m.).
- David's contribution statement entered in the shared Milestone 3 submission document; the agreed 25% was retained.
- Reviewed the checkout snapshot/refactor/recovery and reports branches. Rechecked delivery commit 3432577: 999 Python and 94 frontend tests passed. On that reviewed commit, targeted HTTP probes confirmed failed delivery saves restore orders and flagged admin access, saved delivery-address usage and explicit persistence-error responses. These are findings for that commit, not the final release.

Provenance:
- David's provenance now links #280 and distinguishes backend assistance, generated frontend/tests and generated documentation while describing the actual AI contribution.

Remaining group dependencies:
- Verify the final integrated checkout, snapshot, history, delivery and reports workflows. Recheck any remaining PRs or holds before release.
- Rerun combined regression, real UI workflows, safe failure/restart checks and clean-image Docker assessment on the final commit.
- Build/export and upload the final frontend/backend images. Add working image download links, the assessed commit SHA and verified release/tag to the submission PDF.
- Complete the other contribution statements, final scrum/board updates and submit the team PDF on Canvas before December 4 at 11:59 p.m.
- Slides PDF is due Monday December 7 at 10 a.m.; prepare equal speaking time and the required M2 design explanation. Do not replace it with the new M3 refactor.

Contribution statement in the submission document:
"I worked on the order lifecycle and cancellation flow, including OrderService, shared status rules, safe order updates, the manager order queue and customer cancellation controls. I added tests for permissions, invalid transitions and failed writes, reviewed teammates’ PRs, and checked the order-to-delivery integration."

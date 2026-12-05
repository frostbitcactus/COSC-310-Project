# M3 finish plan - checked 2026-12-03

Repository main is still M2 at 1a65797. GitHub has 7 open PRs and 17 open issues. The issue count includes epics/stories; it is not 17 separate unfinished implementation tasks. No P2/P4 M3 issues or P4 implementation PRs were visible in this audit. Local/unpublished work is not ruled out.

## Tonight: commit the independently ready P2 work

- OrderStatus policy, OrderService retrieval/ownership/transition/cancel and guarded delivery adapter.
- Order schema status/timestamp integration and safe repository replacement retaining snapshots/cart_id.
- Public status/cancel/restaurant queue/admin listing endpoints with OpenAPI descriptions and domain errors.
- Manager queue, customer cancel controls and status refresh.
- Isolated service/repository/API/JavaScript tests, including a delivered order's rejected cancellation and continued retrieval.
- README, provenance, implementation notes, scrum update, task/PR drafts, contribution draft and presentation notes.

A coherent feature commit is safer than committing an arbitrary percentage of files. These changes remain on codex/m3-order-lifecycle, separate from main. Commit the ready implementation tonight; reserve release-dependent work for tomorrow. Do not include personal peer-evaluation files, demo cart data or unrelated local study comments.

## Replies and reviews

- Discord #general: Kamso asked on Dec 3 at 1:03 p.m. to arrange a meeting within two days about slides and M3 completion. David needs to provide availability and his status. Draft below; no Discord message was sent.
- PR #267: changes requested. The latest 57 focused delivery tests passed, but the real order dependency, anonymous reads/ownership, driver filename, safe delivery writes and second-write recovery remain blockers. P2 supplies the adapter; Patrik must wire and test it.
- PRs #263/#271: approvals already posted; focused tests passed. PR #268 approved after code/config review and checking the author's recorded container results, with local Docker rerun unavailable. PR #272 approved for the task-linking/template change. See P2-review-notes.md for links.
- No second independent approval was visible on the PRs just approved, so they are not treated as ready for David to merge under the two-reviewer agreement.

Suggested Discord reply:
"My P2 order lifecycle, cancellation and queue code is ready locally and I'm committing it tonight. Patrik, I have the order-service adapter ready for your delivery code, so the next step is connecting it and testing the failure cases. Tomorrow we need the combined workflow and Docker release checks. For the slides I can cover my order work and my M2 discount-calculation improvement from PR #198. Let's use the meeting to agree the remaining work and our completion percentage."

## Tomorrow: finish the shared release before Friday Dec 4 at 11:59 p.m.

| Owner | Required remaining work |
| --- | --- |
| David/P2 | Create/link the M3 task records and open the P2 PR when authorized; publish the branch, obtain two reviews, address feedback, and resolve shared Order/OrderRepository/manager-page edits. Compile the final README/submission PDF and actual contribution percentages. |
| Patrik/P3 | Finish delivery auth/ownership, default driver path, atomic writes and recovery; replace the production fake order service, add real integration/failure tests, and finish the delivery UI/customer status. Maintain CI/final checklist. |
| Ammaar/P4 | Publish/verify snapshot fields and checkout recovery, historical tests and the three reports. Coordinate shared schema changes, board/reviews and slide-deck assembly. No claim is made that his unpublished work is absent. |
| Kamso/P1 | Finish persistent Compose (#254), demo data/credentials (#255), endpoint auth matrix (#257), historical address scenario (#258), clean release run/docs (#259), image export/download links/tag (#260). Merge reviewed role/helper/image/error/path/template work through the agreed review process. |
| Everyone | Agree final contracts; run all five official scenarios from the UI; test persistence/restart and rejection behaviour; review fixes; agree truthful completion percentage and limitations. |

P1's six current implementation PRs: #272 -> task #250; #263 -> #251; #264 -> #252; #268 -> #253; #269 -> #256; #271 -> #270. Parent records #247/#248/#249 should not be closed by a partial task PR. P3 parent/story records are #265/#266. Do not close unfinished issues simply because tests on a fake pass.

## Final release gate

- Load supplied frontend-m3.tar and backend-m3.tar on a clean Docker setup; start with the submitted Compose/config/data, without rebuilding or editing source.
- All relevant role credentials and persistent data are supplied. Verify restart behaviour.
- Standard fulfillment reaches delivery and reports; unavailable-item and changed-price cases behave correctly; changed addresses preserve older orders; cancellation and invalid transitions behave correctly.
- Rerun the final combined Python/frontend suites and actual browser workflows, recording the assessed SHA and real results.
- Put both Dockerfiles, Compose, required demo data/config under docs/milestone3 as instructed; update README deployment/demo instructions.
- Final Canvas PDF: repository URL, project-board URL, final tag/release, assessed SHA, both downloadable image links and contribution percentages. Board: https://github.com/users/frostbitcactus/projects/3 . The currently observed view is filtered to M1; P4 must ensure the M3 work is represented/tracked appropriately.
- Do not tag m3-release or claim release completion until the clean-image assessment passes. The Canvas team component has a mandatory Docker pass/fail gate.

## Presentation is separate from the Docker assessment

The Dec 1 announcement specifies an in-person 8-10 minute presentation with equal speaking time, evidence for each person's technical contribution and M2 design decision, alternatives/trade-offs and questions. The M3 assignment says 8 minutes; aim for 8 total (about 2 per person) to satisfy both. No live demo. Explain the team's completion percentage and limitations honestly.
Submit the team's slides as PDF by Monday Dec 7 at 10 a.m., regardless of presentation slot. Coordinate timing using the linked presentation schedule; the exact team slot has not been checked here.

Sources checked: official M3 assignment https://canvas.ubc.ca/courses/196634/assignments/2501642 ; presentation announcement https://canvas.ubc.ca/courses/196634/discussion_topics/3153151 ; slides assignment https://canvas.ubc.ca/courses/196634/assignments/2625363 ; repository issues/PRs and Discord #general/#meeting-recaps. These are planning notes, not proof that unfinished checks passed.

# P2 submission work

Prepared 2026-12-03. Official M3 and presentation instructions have now been checked. The independently ready local P2 implementation is being committed tonight; final integration/release work remains pending.

- Publish/link actual P2 implementation tasks and the PR when authorized; obtain two reviews and resolve integration feedback.
- Connect P1 auth/Docker, P3 delivery/recovery and P4 snapshot/reports, coordinating shared schema/repository edits.
- Rerun combined regression, real UI workflows, safe failure/restart checks and the clean-image Docker assessment.
- Compile final README and Canvas PDF with repository/project-board URLs, final tag, assessed SHA, both image download links and agreed contribution percentages. Do not invent missing values.
- Finish group scrum records and track remaining defects honestly. Do not add a fictional decision receipt merely because M2 required one; the checked M3 deliverables call for documented decisions/scrum/provenance but do not explicitly request a separate M3 receipt.
- Give P4 the final contribution/design evidence and rehearse the equal-speaking presentation. Slides PDF due Monday Dec 7 at 10 a.m.; presentation schedule slot still needs checking.

Contribution draft (check against final merged release):
"I worked on the order lifecycle and cancellation flow. I separated order access and state rules into OrderService and a shared status module, added safe status persistence, and connected the manager queue and customer cancellation controls. I added tests for permissions, invalid transitions, saved snapshots and failed writes, and checked the delivery integration and assigned review branches."

M3 refactor draft:
"Previously, the order router handled retrieval and ownership rules directly. I moved those rules into OrderService and centralized lifecycle transitions, so order routes and delivery use the same rules. This reduces duplicated validation and makes it easier to test, at the cost of an extra service and adapter."

For the presentation's required M2 decision, use the separate PR #198 discount-helper evidence in P2-presentation-notes.md. Do not substitute the new M3 refactor for the requested M2 explanation.

AI attribution is recorded in PROVENANCE.md. Final task/PR IDs, reviewer approvals, percentages and release evidence are still pending. Peer Evaluation II was already submitted privately on Canvas and is not included in the repository.

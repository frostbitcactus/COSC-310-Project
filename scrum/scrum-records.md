# PAKD Lunch — Milestone 1 Scrum Records

**Course:** COSC 310 — Software Engineering  
**Prepared by:** Kamso Dozie (@xokado)  
**Date prepared:** October 16, 2026

## About these records

Our team has been meeting on Discord voice calls on Saturday mornings since we started the course project. From what we remember, we started focusing on Milestone 1 around October 3. During these calls, we would go over what each person had finished, what they were still working on, anything slowing them down, and roughly how much longer their tasks would take. This was especially useful when one person's work depended on another person's feature being finished first.

We didn't take detailed notes during the calls, so Kamso put these records together afterward using our Discord messages and what he remembers from the meetings. The quotes are from our actual messages. Where the messages don't show exactly what happened in a call, they provide a general idea.

## 1. Planning and organizing the work

**October 1 — Discord discussion**

Before our first M1-focused Saturday meeting, David shared the GitHub issues he had organized into epics, user stories, tasks, and chores. He asked everyone to check the tasks related to their part of the project. We also discussed some of the restaurant and menu-item decisions, including case-insensitive restaurant name and cuisine filtering.

We talked about how to use the project board so that everyone could see what was actually being worked on. David explained that we should move tasks to **Ready** once we understood them, and only move tasks to **In Progress** when we were actively working on them.

> **David — Oct 1, 2:57 PM:** "when you've fully read and understood what you're supposed to do, move it to ready, and then for whichever one you're actively working on you can move to in-progress"

## 2. Saturday Scrum check-ins

We normally met on Saturday mornings at 10am through Discord voice calls. Everyone would give an update on their work, mention any blockers, and estimate how long their remaining tasks would take. We used those updates to see whether another teammate was waiting on something and to plan what needed to be finished next.

**October 3:** We coordinated a Saturday morning meeting in Discord. Patrik also shared a `Homepage.zip` file that morning to give an example of a website frontend. We don't have written notes from the voice call itself.

**October 10:** The team had discussed using Saturday for finalizing work, but the available chat history doesn't give a detailed record of that call.

There were also discussions during the week when something needed attention before Saturday:

> **Ammaar — Oct 8, 11:33 AM:** "It's meant to be a checkup to see how things are progressing"

## 3. Progress, blockers, and decisions

### October 7 — Checking progress and reviewing code

Kamso asked how everyone was doing with their work, and Patrik asked us to review his PR. Ammaar noticed a few design and invalid-field-handling problems. The team discussed whether those problems should hold up the merge or be tracked as follow-up issues, since they weren't breaking the existing code.

Kamso also mentioned that he needed the updated schemas before he could continue with his next part, which was one of the dependencies we were dealing with. Ammaar later said the PR had been merged and that he would write up the remaining concerns as issues.

> **Kamso — Oct 7, 3:34 PM:** "how are you guys doing in terms of progress?"
>
> **Kamso — Oct 7, 3:44 PM:** "whatever makes things get pushed faster with less issues because i need the updated schemas to work on my next part"

### October 8 — Midweek check-in

The team discussed having another check-in before Saturday. Ammaar explained that this would be for seeing how work was progressing, while Saturday was meant to be more about finalizing things. The messages show the meeting being arranged, but not the details of what was discussed on the call.

### October 14 — Integration problems

By October 14, several PRs still needed reviews or fixes. David pointed out that the team couldn't fully test the menu flow until the single menu-item endpoint and details page in issues #54 and #55 were ready. There were also problems with PR #99 involving button behavior, saving, and error handling.

> **David — Oct 14, 9:59 PM:** "We also still need the single menu item endpoint and details page from #54 and #55 so we can finish testing the full flow."

The next steps discussed were fixing those problems, getting the remaining PRs reviewed, and testing the application together once the necessary changes were merged.

### October 15 — Merge conflicts and remaining reviews

The group was working through merge conflicts and outstanding PR reviews. David and Ammaar discussed which PRs needed another approval or a conflict fix. We also started dividing up the remaining documentation and submission work so that it could happen alongside the last code changes.

> **David — Oct 15, 2:28 PM:** "Once everything is merged we can test the whole thing together, but we can split the admin stuff now so we're not waiting around."

*The October 15 date is based on messages shown as “Yesterday” in the October 16 Discord copy.*

### October 16 — Final coordination

Patrik said he had merged PRs #107, #108, and #109 after they were reviewed. Kamso merged PR #99. David also asked for reviews on PRs #111 and #112, and the team divided up the final work.

Based on the Discord messages, the responsibilities were:

| Team member | Final responsibilities discussed |
| --- | --- |
| Kamso | Scrum records, GitHub board cleanup, and final checks |
| Ammaar | Decision Receipt, changelog, and provenance |
| David | README, API documentation checks, and review coordination |
| Patrik | Submission PDF, release tag URL, and commit SHA |
| Everyone | Review remaining PRs and add their contribution statement and percentage |

> **David — Oct 16, 9:58 AM:** "@Kado can you take the scrum records, board cleanup and final checks? Since we didn’t write meeting notes at the time, we can put together a summary from our messages and what we remember and make clear it was written afterward."

These were assignments discussed in the chat.

## 4. Sprint review

Throughout M1, we used GitHub pull requests to review each other's changes and discussed problems in Discord. The reviews helped catch issues with validation, form behavior, and integration between the restaurant and menu features. Some PRs were merged while others still needed fixes or approvals near the end of the milestone.

The chat shows that we planned to run final tests on the full application once the remaining changes were merged. It doesn't include the results of a final complete test run, so those should be checked against GitHub and the team's test output before submission.

## 5. What we can improve next time

Looking back, our Saturday meetings were useful because everyone had an idea of what the others were doing and which tasks depended on each other. Having the issues organized on GitHub also made it easier to keep track of the work.

One thing that made the end of M1 harder was having several merge conflicts, reviews, and integration tasks left close to the deadline. We also didn't write meeting notes as we went, which is why these records had to be put together afterward.

For the next milestone, We think it would help to write a short summary after each Saturday call with everyone's progress, blockers, estimated finish times, and next steps. We should also try to deal with integration problems and reviews earlier instead of leaving so many near the end. These are my takeaways from the milestone, not minutes from a formal retrospective meeting.

## 6. Decision Recipt

One meaningful engineering decision we made for M1 was agreeing on the format for the restaurant IDs. Originally, we were between assigning ids to restaurants in order of their addition, starting from 1.  However, we realized that with the ordered id, there wouldn’t be a standardized length, which would make it difficult to keep uniform records. Additionally, if there was a deleted restaurant item, there would be a chance of the numbers overlapping, and to get around that you would have to iterate at least once through all the restaurant items to see if a number is taken. ultimately, we decided to go with a generated 15 character uuid with a “rest-“ prefix, because the uuid generation is already a written function, and the chances of a repeat when generated are almost 0.

## 7. Evidence used

- Team Discord messages from October 1–16, 2026, including the dated excerpts above
- My recollection of our regular Saturday morning Discord calls
- GitHub [issues](https://github.com/frostbitcactus/COSC-310-Project/issues) and [pull requests](https://github.com/frostbitcactus/COSC-310-Project/pulls), including the PR numbers discussed in Discord



# M2/M3 retrospective update - written 2026-12-03

This section was reconstructed from Discord #meeting-recaps and #general plus the repository, rather than written as live meeting minutes. Bot summaries are attributed as summaries; they are not evidence that every proposed action was completed.

## M2 records gap

The Nov 9 "Order Schema and PR Reviews" recap reports discussion of David's order/order-item schema, two-reviewer expectations and shared field dependencies. The Nov 14 "Restaurant and Customer PR Review" recap records Patrik walking Ammaar through the manager/customer work, prioritizing manager functionality, with full review still pending at that point. These entries add missing discussion context without claiming final tests were run in those calls. M2 design PR evidence is #198 (David), #200 (Kamso), #243 (Ammaar), #245 (Patrik); the later receipt evidence was merged through #246.

## Nov 29 M3 planning

The "Milestone 3 Split and Open Questions" recap describes a 7:30 p.m. call with David, Patrik, Ammaar and Kamso. It says the group accepted the proposed work split and aimed to finish by Friday, coordinating dependencies. Open points included refactoring scope, extra functionality, restaurant deactivation and unclear presentation deadlines. David subsequently confirmed M3 roles: P1 Kamso, P2 David, P3 Patrik, P4 Ammaar.

## Dec 3 progress/review audit

Kamso asked in #general at 1:03 p.m. for a meeting within two days about presentation slides and M3 completion. A reply/meeting time still needs agreement. The checked Canvas M3 deadline is Friday Dec 4 at 11:59 p.m. The Dec 1 presentation announcement clarifies an in-person, slide-supported presentation with no live demo; PDF slides are due Monday Dec 7 at 10 a.m. The final Docker release is assessed independently.

Main is still the M2 release. Seven PRs and seventeen issues were open in this audit. David's P2 feature is local, so teammates cannot yet consume it from a remote PR. Patrik's delivery PR #267 has service/repository/router tests but still needs real order integration and the access/path/persistence fixes recorded in reviews. Kamso's role, image, auth-error, portable-path and template PRs are published. No P4 implementation PR was visible; this does not exclude Ammaar working locally.

Next actions: commit/publish/review P2 through the agreed process; integrate P3 and P4; finish P1 Compose, seeds and release verification; run the five official workflows and clean-image check; agree contribution percentages/completion figure; record the real release tag, SHA and image links. Do not mark planned or locally tested work as a completed Docker release.

Sources: Discord channels general and meeting-recaps in COSC 310 Group; https://github.com/frostbitcactus/COSC-310-Project/pulls ; official Canvas M3 assignment and presentation links in docs/milestone3/P2-tonight-and-tomorrow.md.


# PAKD Lunch — Milestone 3 Scrum Records

**Course:** COSC 310 — Software Engineering  
**Team:** PAKD Lunch  
**Prepared by:** Patrik Dela Cruz  
**Date:** December 4, 2026

## About these records

These records summarize the team's Milestone 3 planning, implementation coordination, integration discussions, and submission preparation. They were reconstructed from the available Discord meeting recaps, meeting transcript, project discussions, GitHub pull-request activity, and the team's Milestone 3 work-split document.

The November 29/30 planning call established the proposed division of work, interface dependencies, testing expectations, and administrative responsibilities. The subsequent Discord discussions document how the team coordinated pull-request reviews, merge order, frontend conflicts, documentation, and submission preparation.

Timestamps in meeting transcripts and Discord excerpts are retained where available. The date of the latest Discord excerpt was not included, so its discussion is identified separately rather than assigned a specific date. Proposed work, decisions, and completed work are distinguished wherever the available evidence permits.

## 1. Milestone 3 planning and work division — November 29/30, 2026

The team reviewed the Milestone 3 requirements and discussed how to divide the remaining work. The discussion focused on extending the M2 application with order lifecycle management, delivery management, checkout reliability, historical order snapshots, reporting, and a Docker-based release.

The team agreed on the following role assignments:

| Team member | Main responsibility |
|---|---|
| Kamso Dozie | Docker release, access control, demo seed data, and shared error handling |
| David Ibie | Order lifecycle, status transitions, cancellation, and manager order queue |
| Patrik Dela Cruz | Delivery management, drivers, delivery assignment, and delivery progress |
| Ammaar Mahmoud | Checkout reliability, historical order snapshots, and reporting |

The team also divided administrative responsibilities. Kamso was responsible for release images and release documentation; David was responsible for scrum records and submission coordination; Patrik was responsible for CI and final checks; and Ammaar was responsible for board and review tracking and presentation coordination.

### 1.1 Dependencies and interface agreements

The team discussed the importance of agreeing on interfaces before implementation to reduce integration conflicts.

David was responsible for establishing the order status module and the transition interface needed by Patrik. Patrik's delivery implementation depended on the order service for retrieving orders and updating order status. Ammaar's order snapshot work depended on agreement about the order schema, while Kamso's Docker and authorization work needed to support the new endpoints.

The proposed interface agreement included:

- A shared order status definition and transition rules.
- An `OrderService.transition()` interface for order status changes.
- An order repository replacement operation using atomic persistence.
- Additional order snapshot fields for restaurant name, delivery address, subtotal, tax, and delivery fee.
- A shared role-enforcement dependency for new endpoints.
- Delivery and driver schemas, status definitions, and endpoint paths.

The team intended to use test doubles and dependency overrides where another role's implementation had not yet merged. This would allow work to proceed without waiting for every dependency.

### 1.2 Discussion of additional functionality

At [24:20–25:59], Ammaar raised the possibility of implementing extra functionality. The team discussed whether it was mandatory or additional work. The discussion did not establish an assigned extra feature, and the team treated the rubric requirements as the priority.

### 1.3 Repository portability and Docker

At [26:08–27:35], Patrik discussed another group's difficulty cloning and running its repository on a different computer. This reinforced the importance of making the project portable and ensuring that the Docker release could run on a clean machine.

The team identified Docker setup, image compatibility, persistent data, and a clean-machine test as important release requirements.

### 1.4 Refactoring expectations

At [31:09–33:22], the team discussed whether refactoring was expected and how much work it should involve. David raised the question of restaurant deactivation ownership. The team discussed whether a shared active/deactivated schema could address the requirement.

At [36:00–39:44], the team identified possible code-quality improvements, including duplicated logic, unnecessary coupling, centralized validation, magic HTTP status numbers, deprecated classes, and unused functions. Patrik suggested asking the TA how extensive the refactoring was expected to be.

The team agreed to clarify the expected refactoring scope rather than assume that every identified cleanup item was mandatory.

### 1.5 Final role assignments

At [34:25–35:05], the team confirmed the role assignments:

- Kamso Dozie — Docker release, access control, and demo data.
- David Ibie — Order lifecycle and cancellation.
- Patrik Dela Cruz — Delivery management.
- Ammaar Mahmoud — Checkout reliability, historical integrity, and reports.

At [42:19–42:51], David noted that dependencies between team members could be managed through communication. The team agreed to proceed with the work split and the proposed Friday target.

## 2. Implementation responsibilities and coordination

The team used the M3 work-split proposal as the basis for implementation. Each member had a defined area of ownership to reduce overlapping changes and integration conflicts.

### Kamso Dozie — Docker release, access control, and demo data

Kamso was responsible for the backend and frontend Docker images, Nginx reverse proxy, Docker Compose configuration, persistent data paths, and release packaging. Kamso also owned shared role enforcement, demo data, and shared error-handling improvements.

The release requirements included building images for the expected platform, preserving data across restarts, using a fixed authentication secret, and verifying that the exported images could run on a clean machine without rebuilding the project.

### David Ibie — Order lifecycle and cancellation

David was responsible for the order status state machine, order service, status changes, cancellation, manager order queue, and related tests.

The intended implementation centralized order transition rules so that other modules would not independently modify order status. David's service interface was also a dependency for Patrik's delivery workflow.

David additionally held responsibility for scrum records and coordinating the submission materials.

### Patrik Dela Cruz — Delivery management

Patrik was responsible for driver and delivery records, repositories, services, routes, delivery assignment, delivery progression, and completion.

The delivery implementation needed to keep order and delivery status consistent. Delivery-related order changes were expected to go through David's order service rather than directly modifying order records.

Patrik also held responsibility for CI and final verification.

### Ammaar Mahmoud — Checkout reliability, historical integrity, and reports

Ammaar was responsible for checkout hardening, historical order snapshots, persistence-failure handling, and reporting.

The snapshot work ensured that information such as restaurant name and delivery address would remain associated with an order even if the underlying restaurant or customer information changed later.

Ammaar also held responsibility for board and review tracking and presentation coordination.

## 3. Integration and pull-request coordination — Discord discussion

The available Discord excerpt records a later integration and submission discussion. The excerpt does not include a date, but its messages show the team coordinating outstanding pull requests and documentation.

### 3.1 Pull-request status and merge order

At 21:29, David confirmed that a change had been merged.

At 21:31, David asked for an update on the team's current status. At 21:32, Patrik explained that Ammaar would be handling UI changes and that the remaining pull requests needed to be merged, with pull request #264 initially being left until last because it contained the Docker component.

Kamso explained that Ammaar's changes needed to be merged before Kamso could finish his own work. Ammaar reported conflicts with David's frontend branch and said he could merge the changes. The discussion showed that merging additional pull requests was creating further conflicts for other branches.

### 3.2 Separating documentation from frontend changes

At 21:35, Patrik asked David to separate the documentation for his order-lifecycle work into its own branch so that it could be reviewed independently. Patrik also asked for the frontend changes to be removed from pull request #300.

Ammaar initially planned to merge his changes and then overhaul the UI, but decided to complete the overhaul before merging instead.

This discussion established the need to separate documentation and frontend work so that reviews and merges would be easier to manage.

### 3.3 Checkout changes and pull request #295

At 21:39, Patrik shared pull request #295 and asked what should be retained in `app/services/checkout_service.py`. He explained that he did not want to break existing functionality while handling the changes.

Patrik also acknowledged David's documentation and said that he would review it.

This exchange showed that the team was checking how overlapping service changes should be integrated rather than merging them without considering their effects on existing functionality.

### 3.4 Pull request #300

At 21:55, Patrik asked whether pull request #300 should remain open. David responded that it should be closed, and Patrik confirmed that he would close it.

This resolved the immediate question about whether that pull request should continue to be part of the integration process.

### 3.5 Review and merge of pull request #297

At 21:57, Kamso requested a review of pull request #297. David asked whether he should review it, and both Kamso and Patrik confirmed that a review was needed.

At 22:00, Patrik asked whether he should merge the pull request after approving it. At 22:01, Ammaar asked about the estimated completion time for the remaining work.

Patrik subsequently confirmed that he had merged pull request #297.

The discussion demonstrated the team's use of peer review before merging changes.

### 3.6 Docker pull request #264

At 22:04, Kamso explained that he was trying to determine when to merge his remaining work because the team had previously asked him not to merge pull request #264. He noted that he needed the other changes merged to finish his work and that he had organized his tasks according to their dependencies.

At 22:05, Patrik indicated that #264 could be merged. Kamso then asked Patrik to merge it, and Patrik confirmed at 22:07 that he had done so.

Kamso said that he would fix any bugs that appeared afterward.

This was an adjustment to the earlier merge order. Although #264 had initially been left until last because of its Docker component, the team later agreed to merge it so that dependent work could continue.

### 3.7 Scrum records and submission preparation

At 22:07, Kamso raised the need to submit scrum notes and other materials. Patrik responded that he would handle the Canvas submission process and had already set up a button for it.

At 22:08, Ammaar asked how the team would prepare the scrum notes.

At 22:09, Kamso suggested summarizing the Discord discussion, excluding irrelevant material, and combining it with earlier meeting records.

At 22:11, Patrik agreed that the scrum records still needed to be completed and offered to summarize the meeting recaps.

David suggested using the Discord recap tool. At 22:13, Patrik explained that the summaries contained substantial AI-related discussion that should be removed from the formal records. David agreed.

Patrik also stated that he would rely heavily on the previously prepared work-split documents when preparing the summaries.

At 22:13–22:14, David said that he would close issues #274 and #273. The team continued discussing the remaining submission work.

At 22:15, David expressed that he wanted to complete the submission, and Patrik confirmed that the team was working toward that goal.

## 4. Progress, blockers, and decisions

### Progress recorded

- The team established the M3 role assignments and implementation boundaries.
- The team identified the interfaces and dependencies required for order lifecycle and delivery integration.
- The team discussed Docker portability and clean-machine verification as release requirements.
- Pull request #297 was reviewed, approved, and merged.
- Pull request #264 was merged after the team reconsidered its earlier merge order.
- The team decided to close pull request #300.
- Patrik agreed to review David's documentation.
- David identified issues #274 and #273 for closure.
- The team discussed using Discord recaps and earlier meeting records to prepare scrum documentation.

### Blockers and coordination issues

- Frontend merge conflicts were reported between Ammaar's changes and David's frontend branch.
- Repeated merges were creating additional conflicts in other branches.
- Kamso needed other pull requests merged before he could complete dependent work.
- The team needed clarification about which checkout-service changes should be retained in pull request #295.
- Scrum documentation and submission preparation were still being coordinated in the available Discord excerpt.

### Decisions recorded

- The team retained the four-person M3 work split: Kamso for Docker and access control, David for order lifecycle, Patrik for delivery management, and Ammaar for checkout reliability and reporting.
- Documentation changes were to be separated from frontend changes for independent review.
- Pull request #300 was to be closed.
- Pull request #297 was reviewed and merged.
- Pull request #264 was subsequently approved for merging and merged.
- Scrum records would be based on relevant Discord summaries and earlier meeting records, with irrelevant AI-related discussion excluded.
- Patrik would coordinate the Canvas submission process and meeting recap summaries.

## 5. Sprint review

Milestone 3 required the team to integrate multiple new subsystems while preserving the existing M2 application. The work split separated order lifecycle, delivery management, checkout reliability and reporting, and Docker release responsibilities.

The planning discussion identified the main technical dependencies before implementation. In particular, the delivery workflow depended on David's order transition interface, while Kamso's Docker work needed to support the completed endpoints and seed data.

The later Discord discussion showed that integration required active coordination. Frontend conflicts, overlapping service changes, and dependency-related merge delays affected the order in which pull requests could be merged. The team responded by discussing merge order, separating documentation from frontend changes, requesting reviews, and adjusting the decision about pull request #264.

The available evidence confirms the merges of pull requests #297 and #264 and the decision to close #300. It does not, by itself, establish that the complete Docker release, clean-machine test, all five end-to-end scenarios, or final submission had been completed.

## 6. What the team can improve next time

### Earlier integration

The team encountered conflicts as multiple branches were merged. Future work should integrate small changes earlier and communicate shared-file changes before they accumulate.

### Clearer dependency tracking

The M3 work split identified dependencies between Kamso, David, Patrik, and Ammaar. The team should continue tracking these dependencies explicitly and merge interface changes early so that other members can work against stable contracts.

### More focused pull requests

Separating documentation changes from frontend changes makes review easier. Pull requests should focus on one area of work where possible, with clear descriptions of affected files and dependencies.

### Earlier reviews

The discussion around pull request #297 showed that team members needed to coordinate reviews before merging. Reviews should be requested as soon as a pull request is ready rather than waiting until the end of the milestone.

### Scrum documentation throughout the milestone

The team discussed preparing scrum records from Discord summaries near the submission period. Keeping short records after each meeting would reduce the amount of reconstruction needed at the end of the milestone.

### Earlier release verification

Docker was initially held back because of its integration role. The team should continue testing the Docker setup as features merge, rather than leaving the full release verification until the final stage.

## 7. Decision Receipt

| Decision | Reason | Evidence |
|---|---|---|
| Assign Docker release and access control to Kamso, order lifecycle to David, delivery management to Patrik, and checkout reliability and reporting to Ammaar | Separate implementation ownership and reduce shared-file conflicts | M3 planning call, [34:25–35:05] |
| Centralize order status transitions in David's order service | Keep order and delivery state consistent | M3 work-split proposal and interface agreement |
| Have Patrik use David's order service for delivery-related order changes | Avoid direct order-repository changes from the delivery subsystem | M3 work-split proposal |
| Use test doubles while dependencies are not yet merged | Allow implementation to proceed in parallel | M3 work-split proposal |
| Separate David's documentation from frontend changes | Make review and integration easier | Discord discussion, 21:35 |
| Close pull request #300 | The team decided not to keep the pull request open | Discord discussion, 21:55–21:56 |
| Merge pull request #297 after review | Complete the review and integration process | Discord discussion, 21:57–22:01 |
| Merge pull request #264 after reconsidering the merge order | Kamso needed the dependent changes merged to continue his work | Discord discussion, 22:04–22:07 |
| Prepare scrum records using relevant Discord summaries and earlier meetings | Consolidate the team's meeting evidence for submission | Discord discussion, 22:07–22:15 |

## 8. Evidence used

1. **M3 planning call transcript — “Milestone 3 Split and Open Questions”**
   - Started timestamp: `2026-11-30T02:30:30.072Z`
   - Duration: 45 minutes, 38 seconds.
   - Relevant transcript sections: [01:33–02:24], [05:58–06:20], [24:20–27:35], [31:09–39:44], and [42:19–42:51].

2. **PAKD Lunch — Milestone 3 Work Split**
   - Proposal for team approval.
   - Includes role assignments, interface agreements, coding responsibilities, task dependencies, administrative responsibilities, presentation topics, and final acceptance checklist.
   - The team used this work split as the basis for its M3 implementation responsibilities.

3. **Discord integration and submission discussion**
   - Messages from David, Patrik, Kamso, and Ammaar.
   - Relevant timestamps: 21:29–22:15.
   - Covers pull requests #295, #297, #300, and #264; frontend conflicts; documentation review; scrum records; and Canvas submission coordination.

4. **M2 scrum and retrospective evidence**
   - November 9 recap: “Order Schema and PR Reviews.”
   - November 14 recap: “Restaurant and Customer PR Review.”
   - Relevant M2 design pull requests: #198, #200, #243, and #245.
   - Receipt evidence was later merged through #246.

5. **M3 progress and review audit — December 3, 2026**
   - Discord `#meeting-recaps` and `#general`.
   - GitHub pull-request and issue activity.
   - Canvas M3 assignment and presentation information referenced in `docs/milestone3/P2-tonight-and-tomorrow.md`.

6. **Project repository**
   - Branch context: `features/milestone-2/integration`.
   - GitHub issues, pull requests, and implementation history were used to distinguish planned work from visible implementation and review activity.

---

**Record limitation:** These records reflect the evidence available at the time of preparation. A Discord proposal, recap, approval, or merge message is not treated as proof that a separate acceptance test, Docker release, or end-to-end workflow passed. Those outcomes should only be recorded as complete when supported by repository, CI, or release evidence.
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

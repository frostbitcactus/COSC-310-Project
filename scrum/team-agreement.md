1. Team Values

We want to build a project we are proud to show in our portfolios and earn the strongest grade we can. We will plan our work and coordinate closely so we can complete and stabilize the required tasks early, with the goal of leaving enough time to implement all approved op1onal features. We will only take on extras once the required features are reliable, while keeping time for tes1ng, documenta1on, and Qnal improvements.

• Communica1on: Keep the group updated, ask ques1ons, and bring up problems early.

• Shared eTort: Finish the work we take on, help when someone is stuck, and avoid leaving one person to pull everything together at the end.

• Quality: Test our work, review each other’s changes, and make sure we can explain what we submit. Finish the required features before taking on extras

2. Meetings

We will meet every Saturday at 10:00 AM PDT through a Discord call. Mee1ngs will last about 45–120 minutes, depending on the tasks we need to discuss or work through. At each meet1ng, everyone will show their progress, explain any problems, and agree on their next tasks. We will take turns keeping short notes with decisions, task owners, and deadlines. Notes will be added to the repository and linked in Discord within 24 hours. Everyone should make an effort to attend every meet1ng. If someone cannot attend, they must give at least 24 hours no1ce, except in an emergency, when they should no1fy the team as soon as possible. Within 24 hours after the meet1ng, they will read the notes and send the team a catch-up plan sta1ng what they missed, what they will do, and when they will finish. The team will review whether that timeline is reasonable and whether anyone else’s work depends on it, then agree on a deadline.

3. Communication

We will use the appropriate Discord channel for everyday messages, progress updates, ques1ons, and mee1ng informa1on. For something urgent, such as a problem putting a deadline within the next 24 hours at risk, we will text or call the person needed and post a summary in the appropriate Discord channel. We will exchange phone numbers privately. The GitHub Project Board will be our main record of tasks, owners, deadlines, and progress. Important decisions made in a call or private chat must also be shared with the whole team and recorded in the relevant GitHub issue or mee1ng notes.

4. Response Expectations

Everyone should acknowledge team messages within 24 hours. If a full answer or code review needs more t1me, a quick reply saying when it will be ready is enough. Nobody is expected to reply during sleep, class, or work. If someone expects to be unavailable for more than 24 hours, they should tell the group when possible and flag any tasks that need covering. Two missed response windows in two weeks without no1ce will lead to the team discussion described in Section 6.

5. Respect and Professional Conduct

We will listen without interrup1ng, give everyone a chance to contribute, and explain why we disagree with an idea. Personal insults, discriminatory comments, mocking questions, and repeatedly talking over someone are not acceptable. We will rotate the meeting facilitator each week. For progress updates and major decisions, each member will have an uninterrupted turn before open discussion. The facilitator will invite anyone who has not spoken, stop interruptions, and keep discussion focused on the issue. Written input is welcome and will be considered before a decision. Asking for help is part of working together. When helping, we should explain the solution so the person can still understand and own their work. Every member must be able to explain, validate, test, and take responsibility for any code they push to the repository. This is a core expecta1on and applies equally to code written independently, adapted from external sources, or produced with AI assistance. Externally assisted content will be recorded in docs/PROVENANCE.md as required by each milestone.

6. Accountability

Each GitHub task will have an owner, a target date, and a clear descrip1on of what needs to work before it is finished. Before a pull request can be merged, its author must obtain reviews and approval from two other team members and address any requested changes. Authors cannot approve their own pull requests. We will update tasks when progress changes and before each weekly mee1ng, then check whether the workload is fair. Commit counts and lines of code will not be used to measure someone’s effort. We will "aim" to complete each milestone 48 hours before its course deadline, including the required implementation, reviews, tests, and documenta1on. The remaining time will be used for a final check and any unexpected fixes. If someone is falling behind, they should tell the team before their task is due, explain what remains, and ask for help or agree on a revised deadline. If someone misses assigned work, we will discuss it as a team. The member will explain what is unfinished and what help they need. Together, we will agree on the remaining work and a specific recovery deadline, check that it fits the project timeline, and record the plan on the GitHub board. Before finalizing this agreement, we must decide what happens if someone misses a task deadline or the agreed recovery deadline, including when work is reassigned and when we involve the TA or instructor.

7. Decision Making

We will discuss major decisions together and try to reach agreement. For non-urgent decisions, everyone will have at least 24 hours to comment. If we s1ll disagree, we will vote, with three out of four votes needed to move forward. No reply does not count as agreement. Proposed tie-breaking rule to confirm: for a 2–2 tie, compare both op1ons against the requirements, effort, testability, and integra1on risk. If the disagreement is technical, agree on a short experiment and what result would favour each option, then review the evidence within 24 hours. If both options meet the requirements equally well, prefer the simpler option that is easier to change later. If we s1ll disagree about that choice, ask
the TA for guidance and continue unaffected work.

8. Conflict Resolution

The people involved will first talk through the specific problem and what would help resolve it. If it is s1ll unresolved after two days, another teammate will help lead a discussion where everyone can speak without interrup1on. We will write down the agreed action and a date to check whether it worked. If it has not been resolved by then, we will contact the TA or instructor. Serious harassment or safety concerns can be raised with course staff immediately.

9. Anticipated Challenges

• Working separately: Agree on shared API and data changes before coding, show how our features connect during weekly mee1ngs, and merge small changes regularly.

• Busy schedules or uneven workloads: Share known concflicts early, review task sizes each week, and agree explicitly when work needs to be reassigned.

• Getting stuck or rushing: Post the problem and what we have tried that day, arrange help, and plan task deadlines around our target of completing each milestone 48 hours early.

• Broken integration or gaps in understanding: Use feature branches and pull requests, with no direct implementa1on commits to main or self-approval. Obtain approval from two other members before merging. Important pull requests should include test evidence, such as the tests run and their results, especially for shared interfaces, data formats, API contracts, and authentication Rotate reviewers, explain our code, keep setup instructions current, and run the full test suite before submission. Tests must not change committed application data.
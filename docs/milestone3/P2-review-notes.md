# M3 review record - 2026-12-03

These reviews were posted with David's authorization. Recheck changed heads before using them as current approvals. No merge was performed.

| PR | Reviewed head | Posted result | Evidence |
| --- | --- | --- | --- |
| #263 shared roles | ce48b6c | Approved | 54 focused auth-router tests passed; token/account validation reused; resource ownership remains a service check. |
| #271 portable picture paths | c645fd8 | Approved | 121 focused schema/update tests passed; JSON slashes normalized while Python Path objects retained. |
| #268 nginx frontend | d84a1d6 | Approved, local runtime limit stated | Inspected Dockerfile/config and author's recorded proxy/auth/cart/checkout container checks. Docker daemon unavailable here; clean Compose assessment still pending. |
| #267 delivery draft | 221b5ab | Changes requested | 57 focused service/repository/router tests passed. Real P2/P3 create/assign/pickup/complete probe passed; simulated second write reproduced inconsistent states. |
| #272 task/PR links | dadda35 | Approved | Documentation-only template change distinguishes completed task-closing links from parent/dependency references and retains two-reviewer requirement. |

Review links:
- #263: https://github.com/frostbitcactus/COSC-310-Project/pull/263#pullrequestreview-6178115617
- #271: https://github.com/frostbitcactus/COSC-310-Project/pull/271#pullrequestreview-6178128156
- #268: https://github.com/frostbitcactus/COSC-310-Project/pull/268#pullrequestreview-6183649166
- #267: https://github.com/frostbitcactus/COSC-310-Project/pull/267#pullrequestreview-6183659439
- #272: https://github.com/frostbitcactus/COSC-310-Project/pull/272#pullrequestreview-6183671453

## Remaining delivery findings

- Production routing still creates a new empty FakeOrderService, so current passing tests do not prove real persisted-order integration. Wire P2's OrderService(...).for_delivery().
- Delivery GET routes require authentication/ownership; create/assign must verify the manager's restaurant ownership. The current manager-only dependency also needs alignment with the approved admin policy.
- Default get_driver_path selects data/driver.json while the seed is data/drivers.json; temporary injected files hide the mismatch in tests.
- DeliveryRepository writes directly with w; interrupted serialization can truncate the file. Use safe temporary replacement and failure tests.
- Pickup/completion change the order before saving delivery. If the delivery write fails, states disagree. P2 supplies guarded restore_after_failure; P3 must call it and handle failed compensation, with real integration/failure tests.

The happy-path and failure probes used isolated exports and temporary JSON files. They did not change the user/demo persistence files. The 57 delivery tests use a fake order dependency, which is why the additional real-service integration probe matters.

# Issue #63: validation

Run locally on 2026-10-10. Existing task PR is open. The latest local changes have not been committed or pushed.

`/Users/david/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node --test frontend/tests/menu-item-logic.test.mjs frontend/tests/menu-item-form.test.mjs`

```text
✔ missing restaurant ID prevents requests and keeps form disabled (0.797709ms)
✔ unknown restaurant displays an error and cannot be submitted (0.116291ms)
✔ add form submits correct fields and offers another item after success (0.1825ms)
✔ duplicate pending submission is ignored (0.084625ms)
✔ save failure keeps input and allows retry (0.093792ms)
✔ blank name gives validation feedback without submitting (0.055917ms)
✔ edit loads existing values and sends only changed price and availability (0.330541ms)
✔ unchanged edit avoids an unnecessary request (0.065125ms)
✔ wrong-restaurant detail response keeps edit form disabled (0.076ms)
✔ missing menu item shows load error (0.093333ms)
✔ form converts numbers and keeps spaces inside names (0.632583ms)
✔ form rejects invalid name:   (0.088ms)
✔ form rejects invalid menu_category:  (0.031625ms)
✔ form rejects invalid picture_path:   (0.029083ms)
✔ form rejects invalid original_price:  (0.039417ms)
✔ form rejects invalid original_price: -1 (0.038166ms)
✔ form rejects invalid original_price: Infinity (0.036167ms)
✔ form rejects invalid discount_fraction:  (0.028ms)
✔ form rejects invalid discount_fraction: -0.1 (0.040083ms)
✔ form rejects invalid discount_fraction: 1.1 (0.063ms)
✔ update contains only changed fields, including false and zero (0.299958ms)
✔ URLs keep both IDs and encode special characters (0.038708ms)
✔ save sends POST to the correct URL (9.291959ms)
✔ save sends PATCH to the correct URL (0.10325ms)
✔ edit loads the agreed detail endpoint (0.103042ms)
✔ API reports 404 errors clearly (0.1865ms)
✔ API reports 422 errors clearly (0.090625ms)
✔ API reports 422 errors clearly (0.07025ms)
✔ API reports 500 errors clearly (0.066958ms)
✔ unreadable server response produces a useful error (0.069916ms)
✔ network errors propagate so the form can show failure (0.321958ms)
ℹ tests 31
ℹ suites 0
ℹ pass 31
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 44.667334
```

## October 14 branch update

Prepared against main at 91660caa. `python -m pytest -q`: 138 passed, 1 existing dependency warning.
Menu-item JavaScript checks: 31 passed.

## October 15 integration update

Prepared against main at de1a3f9f. 157 Python tests passed, 1 existing dependency warning. Both menu read and write routers are preserved where applicable.

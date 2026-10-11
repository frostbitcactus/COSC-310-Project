# Issue #59: validation

Run locally on 2026-10-10. Existing task PR is open. The latest local changes have not been committed or pushed.

`/Users/david/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node --test frontend/tests/menu-item-logic.test.mjs frontend/tests/menu-item-form.test.mjs`

```text
✔ missing restaurant ID prevents requests and keeps form disabled (0.614583ms)
✔ unknown restaurant displays an error and cannot be submitted (0.394167ms)
✔ add form submits correct fields and offers another item after success (0.1675ms)
✔ duplicate pending submission is ignored (0.08ms)
✔ save failure keeps input and allows retry (0.100375ms)
✔ blank name gives validation feedback without submitting (0.059916ms)
✔ add-only form rejects edit URLs (0.048041ms)
✔ form converts numbers and keeps spaces inside names (0.801625ms)
✔ form rejects invalid name:   (0.091375ms)
✔ form rejects invalid menu_category:  (0.036833ms)
✔ form rejects invalid picture_path:   (0.029542ms)
✔ form rejects invalid original_price:  (0.034458ms)
✔ form rejects invalid original_price: -1 (0.030792ms)
✔ form rejects invalid original_price: Infinity (0.034833ms)
✔ form rejects invalid discount_fraction:  (0.028042ms)
✔ form rejects invalid discount_fraction: -0.1 (0.035833ms)
✔ form rejects invalid discount_fraction: 1.1 (0.065667ms)
✔ URLs encode restaurant IDs (0.049209ms)
✔ save sends POST to the correct URL (19.200542ms)
✔ API reports 404 errors clearly (0.202542ms)
✔ API reports 422 errors clearly (0.110958ms)
✔ API reports 422 errors clearly (0.091083ms)
✔ API reports 500 errors clearly (0.096834ms)
✔ unreadable server response produces a useful error (0.091417ms)
✔ network errors propagate so the form can show failure (0.052084ms)
ℹ tests 25
ℹ suites 0
ℹ pass 25
ℹ fail 0
ℹ cancelled 0
ℹ skipped 0
ℹ todo 0
ℹ duration_ms 67.539042
```

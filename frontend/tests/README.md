# Menu form tests

Using Node.js 24, run from the repository root:

```sh
node --test frontend/tests/*.test.mjs
```

No npm installation is required. The tests use Node's built-in test runner.

- menu-item-logic.test.mjs checks input conversion, validation, partial updates, request URLs and methods, and error responses.
- menu-item-form.test.mjs checks the form controller using small stand-in page elements and simulated API calls. It covers loading, creation, editing, failures, retries, and duplicate-submit protection.

These are unit tests, not a substitute for running the browser against the final FastAPI menu endpoints. See docs/menu-item-write-handoff.md for remaining integration work.

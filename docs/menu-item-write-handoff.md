# Menu-item write work

Branch: `codex/menu-item-write-tasks`, based on the creation-schema work in PR #85.
Issues: #57, #60, #61, #59, #63.

## Implemented

- Partial update schema: omitted fields stay unchanged; supplied null values are rejected; an empty update changes nothing. This null-handling choice needs team review.
- Separate write repository: creation, updates, duplicate-ID checks, matching both item and restaurant IDs, and preservation of other records.
- Add/edit form: loads categories, validates input, sends only changed fields for edits, displays errors, and prevents duplicate submissions while saving.

## Repository interface

```python
repository = MenuItemWriteRepository(menu_data_path)
created = repository.create_menu_item(data, restaurant_id, menu_item_id)
updated = repository.update_menu_item(data, menu_item_id, restaurant_id)
```

Creation returns a stored dictionary. Updates return a dictionary or None when no matching item belongs to the restaurant. Future service code should convert results to the shared MenuItemReading response model. The service supplies IDs and must check restaurant existence and category membership, generate IDs, and calculate response-only discount values.

The path is injected by the caller. Its parent directory must exist. Creation can initialize a missing file. Malformed existing data is not overwritten. Writes finish in a separate file before replacing the stored file. A shared lock protects writers in one Python process, not multiple server processes.

## Remaining integration

- Ammaar's shared MenuItemReading model (#20) and menu-reading endpoints.
- David's create/update services and routes (#58 and #62).
- Shared menu data-path configuration and router registration owned by Patrik.
- Navigation integration with Kamso's screens.
- Final real-endpoint checks for #59 and #63 before marking those issues Done.

Add form: `/app/menu-item-form.html?restaurant_id=RESTAURANT_ID`.
Edit form: add `&item_id=ITEM_ID` to that URL.
The forms use real requests by default; saving requires the pending POST/PATCH endpoints.

## Validation

- Menu-related Python tests: 71 passed, including 35 existing creation-schema tests.
- Full Python suite: 92 passed, 1 failed, 1 warning. The existing failure is test_create_restaurants_invalid_review_count_router, which expects an id in a 422 validation-error response.
- JavaScript tests: 31 passed using Node 24.19.0.
- Browser checks with a disposable API simulator: successful creation, price rounding, edit prefill, and updates with price 0 and availability false.
- Representative data files were not changed.

These browser checks do not establish integration with the final FastAPI endpoints. Current CI runs pytest only. Coordinate with the CI owner before adding the frontend test command.

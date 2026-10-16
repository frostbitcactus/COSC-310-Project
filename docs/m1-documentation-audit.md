# M1 documentation audit

Updated on October 16, 2026 against main ec4110f, after pr 99, 107, 108, 109, and 110 merged. This documentation update still requires review and merge.

## Changes

- Replace README placeholders with setup, frontend pages, API endpoints, data settings, and test commands.
- Document case-insensitive restaurant filtering, generated IDs, partial menu updates, category rules, and calculated discounts.
- Describe API operations, path/query parameters, request/response schemas, and applicable error responses in OpenAPI.
- Document restaurant PATCH 400 responses for explicit nulls and removal of categories used by menu items.
- Clarify that the menu file's parent directory must exist and the restaurant file must already exist, as requested in the review.

## Validation

- After merging the final feature code locally: 225 Python tests and 31 menu form JavaScript tests passed. One existing TestClient dependency warning remains.
- Earlier isolated runtime checks verified health, lists, filters with no matches, restaurant details, menus, item details, missing targets, item creation/updates, rejected inputs, and saved values through a fresh application client.
- Runtime checks on the merged restaurant update implementation rejected null for all ten required fields and rejected removal of used categories without changing either data file; a valid name update succeeded.
- Browser integration verified editing item price/availability, reloading the form, and retrieving the updated details.
- Swagger UI rendered all nine API operations. Documentation tests also check descriptions, parameters, schemas, and /docs availability.
- Restaurant forms passed six JavaScript checks for successful saves, rejected server responses, and network failures.
- Commands were run with the existing local Python and Node installations. A separate clean environment and Windows setup verification remain team release checks.

## Findings resolved in pr 99

The original audit reproduced category removal leaving existing menu items outside the restaurant's categories, and explicit null values being written into required restaurant fields. Patrik added checks before writing and isolated menu test data. Rechecks confirmed rejected operations preserve the restaurant and menu files. The final merged code is included in the passing suite above.

## Remaining release checks

- Obtain the documentation PR approvals and merge it.
- Run the final README setup and persistence checks with the teammate responsible for issue 73.
- Confirm every member can run and explain the final submitted version.

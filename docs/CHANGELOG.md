# Changelog

All notable changes to this project are documented here, most recent first.

## Entry format

- **Milestone number** — which milestone/release the entry ships under (e.g. `M0`, `M1`), set once as the section heading.
- **Date of commit** — attached once to the milestone heading (`## [M0] - YYYY-MM-DD`), not to each individual entry.
- **Imperative voice** — "Add restaurant repository," not "Added restaurant repository" or "Adds restaurant repository."
- **Author** — the GitHub handle of whoever wrote the code, not the reviewer.
- **Added, Changed, or Fixed** — which subheading the entry belongs under, matching the kind of change it is.

Example entry:

```

## [M0] - 2026-09-27

### Added
- repository: Add RestaurantRepository with JSON read support. (#3, @davidibie)
```

## [M2] - 2026-11-09

### Added
- schema: Add order and order item models with validation tests. (#127, @davidibie)

## [M1] - 2026-10-16

### Changed
- frontend: Connect restaurant selection and menu item selection to the add/edit forms, clear stale selections, and handle empty/error states. (#72, @davidibie)
- tests: Cover manager navigation and correct the manager page test URL. (#72, @davidibie)
- docs: Clarify data file requirements and document restaurant update rejection responses after final feature merges. (#71, #76, @davidibie)

## [M1] - 2026-10-15

### Changed
- docs: Complete setup, navigation, endpoint, configuration, and test instructions in the README. (#71, @davidibie)
- docs: Describe restaurant and menu write parameters, outcomes, and health responses in OpenAPI. (#76, @davidibie)

### Added
- tests: Check API descriptions, documented parameters, request/response schemas, and interactive documentation. (#76, @davidibie)

## [M1] - 2026-10-10

### Added
- service: Add menu-item partial updates with restaurant and category checks. (#62, @davidibie)
- route: Add PATCH /restaurants/{restaurant_id}/menu/{item_id} with 200, 404, and 422 responses. (#62, @davidibie)
- tests: Add isolated update service and endpoint tests, including create then update. (#62, @davidibie)
- service: Add menu-item creation rules, unique IDs, and calculated response prices. (#58, @davidibie)
- route: Add POST /restaurants/{restaurant_id}/menu with 201, 404, and 422 responses. (#58, @davidibie)
- config: Add a configurable menu-item data path and register the write router. (#58, @davidibie)
- tests: Add isolated creation service and endpoint tests. (#58, @davidibie)

### Fixed
- tests: Compare picture paths as Path objects so separators can differ by operating system. (@davidibie)

## [M1] - 2026-10-08

### Added
- frontend: Add edit prefill, PATCH requests, changed-field updates, and edit tests. (#63, @davidibie)
- frontend: Add menu-item creation form, input validation, error feedback, and duplicate-submit tests. (#59, @davidibie)
- repository: Add menu-item partial updates with restaurant matching and preservation tests. (#61, @davidibie)
- schema: Add partial menu-item updates with rounding, protected fields, and explicit-null rejection. (#60, @davidibie)
- repository: Add menu-item creation, duplicate-ID checks, safe writes, and isolated creation tests. (#57, @davidibie)
- schema: Add MenuItemWriting with required-field checks, price rounding, discount limits, and protection against client-supplied IDs. (#56, @davidibie)
- tests: Add menu-item schema tests for valid and invalid input, defaults, protected fields, whitespace handling, and price rounding. (#56, @davidibie)
- docs: Record assistance and validation results for the menu-item schema and tests in PROVENANCE.md. (#56, @davidibie)
- schema: Add MenuItem for stored menu items and MenuItemReading with calculated discounted_price and is_discounted fields. (#20, @frostbitcactus)
- tests: Add shared example menu-item records in conftest.py and schema tests for MenuItem and MenuItemReading. (#20, @frostbitcactus)
- schema: Add restaurant and menu-item ID patterns to their schema files and enforce them on RestaurantReading and MenuItem. (#20, @frostbitcactus)
- tests: Add ID format tests for valid IDs, wrong prefixes, wrong lengths, uppercase or non-hex characters, and surrounding text. (#20, @frostbitcactus)
- ci: Add GitHub Actions workflow that runs pytest on pull requests and pushes to main. (#66, @frostbitcactus)
- docs: Add CHANGELOG.md with the agreed entry format. (#78, @frostbitcactus)
- config: Add get_menu_items_path (the same function as #58) and register the menu read router. (#51, @frostbitcactus)
- repository: Add MenuItemReadRepository to read a restaurant's stored menu items. (#51, @frostbitcactus)
- api: Add GET /restaurants/{restaurant_id}/menu with a menu service that calculates discounted prices and returns 404 for unknown restaurants. (#52, @frostbitcactus)
- frontend: Add the menu browsing page with loading, empty, not-found, and error states, marked unavailable items, and item links that keep both IDs. (#53, @frostbitcactus)
- tests: Add menu repository, service, route, and frontend tests, with shared restaurant and menu file fixtures in conftest.py. (#51, #52, #53, @frostbitcactus)
- api: Add GET /restaurants/{restaurant_id}/menu/{item_id}, with item lookup by item and restaurant ID and 404s for unknown restaurants, missing items, and items from another restaurant. (#54, @frostbitcactus)
- frontend: Add the menu-item detail page with loading, not-found, and error states and a link back to the same restaurant's menu. (#55, @frostbitcactus)
- tests: Add menu-item lookup repository, service, route, and frontend tests. (#54, #55, @frostbitcactus)

### Changed
- schema: Make MenuItemWriting the base model that MenuItem and MenuItemReading extend, and default discount_fraction to 0.0. (#20, @frostbitcactus)
- ci: Update actions/checkout and actions/setup-python to v7 to run on Node.js 24. (#66, @frostbitcactus)
- docs: Document the rest-/menu- ID format in the API and storage contracts, and update frontend mock restaurant IDs to match. (#20, @frostbitcactus)
- docs: Update the menu endpoint's status codes and the menu read repository's return type in the API and storage contracts. (#52, @frostbitcactus)
- frontend: Make the mock restaurant and menu data mirror the real data files, keeping one mock-only unavailable item. (#53, @frostbitcactus)
- docs: Update the menu-item endpoint's status codes and the read repository's get_by_id return type in the API and storage contracts. (#54, @frostbitcactus)

### Fixed

## [M2] - 2026-11-20

### Changed
- repository: Preserve stable cart IDs, atomic writes and one active cart per customer. (#125, #161, @xokado)
- service: Share discounted prices, currency rounding, food tax and delivery totals with checkout. (#126, @xokado)
- service: Preserve active-cart retrieval and close-after-order operations. (#125, @xokado)
- service: Validate customer, item, quantity and restaurant rules before cart additions. (#162, @xokado)
- api: Use real customer authentication and shared menu orderability for cart requests. (#163, @xokado)
- service: Return current cart prices and authoritative totals. (#166, @xokado)
- api: Update quantities, remove items and clear carts with persistence and ownership checks. (#169, @xokado)
- frontend: Connect menu cart controls to authenticated requests and test real handlers. (#164, @xokado)
- frontend: Load the cart page and display backend totals and status messages. (#167, @xokado)
- frontend: Refresh cart edits from server responses and test errors and empty transitions. (#170, @xokado)
- tests: Verify real sign-in, menu, cart edits and reopened storage totals. (#171, @xokado)
- api: Expose authenticated cart retrieval and add-item endpoints. (#163, @xokado)
- tests: Cover cart authentication, retrieval, repeated additions, and unknown items. (#163, @xokado)
- frontend: Add the cart page with empty, unavailable, loading, error, and backend-total states. (#167, @xokado)
- tests: Cover cart total rendering and unavailable/empty states. (#167, @xokado)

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

## [M1] - 2026-10-08

### Added
- schema: Add MenuItemUpdating with partial-field validation and protected IDs. (#60, @davidibie)
- repository: Add menu-item creation and updates with stable IDs, record preservation, and safe file replacement. (#57, #61, @davidibie)
- frontend: Add menu-item add/edit forms with validation feedback, partial updates, and duplicate-submit protection. (#59, #63, @davidibie)
- tests: Add isolated writer/schema tests and frontend controller/API tests. (#57, #60, #61, #59, #63, @davidibie)
- docs: Record assistance, test evidence, and remaining menu integration work. (#57, #60, #61, #59, #63, @davidibie)
- schema: Add MenuItemWriting with required-field checks, price rounding, discount limits, and protection against client-supplied IDs. (#56, @davidibie)
- tests: Add menu-item schema tests for valid and invalid input, defaults, protected fields, whitespace handling, and price rounding. (#56, @davidibie)
- docs: Record assistance and validation results for the menu-item schema and tests in PROVENANCE.md. (#56, @davidibie)

### Changed

### Fixed

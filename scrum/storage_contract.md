# M1 Storage Contract

**This only serves as a suggestion**

## Repository Layer
The restaurant and menu item repository should be in different files.
- restaurant_repository
- menu_item_repository

**ID Creation**
```
    import uuid
    new_id = str(uuid.uuid4()).replace("-", "")[:15]
```
The code block above is what create the the random suffix for the restaurant's **id** and menu item's **id** and **restaurant_id** .

The suffix is prefixed with `rest-` for restaurant IDs and `menu-` for menu item IDs. The agreed patterns are defined as `RESTAURANT_ID_PATTERN` in `app/schemas/restaurant.py` and `MENU_ITEM_ID_PATTERN` in `app/schemas/menu_item.py`; stored records that do not match them fail validation when read.

**Restaurant JSON Path**: data/restaurants.json

**Menu Item JSON Path**: data/menu_items.json

**Images** : data/images/[filename]

## Restaurant Repository Layer Function Names (In Progress)

- `get_all() -> list[RestaurantReading]`
- `get_by_id(restaurant_id : str) -> RestaurantReading | None`
- `create_restaurant(restaurant_id : str, data : RestaurantWriting) -> RestaurantReading`
- `update_restaurant(restaurant_id : str, data : RestaurantUpdating) -> RestaurantReading | None`

## Menu Item Repository Layer Function Names

All menu item reads and writes go through one `MenuItemRepository` (`app/repositories/menu_item_repository.py`), used by one `MenuItemService` and one menu router. Every method returns the stored `MenuItem` model; the service adds the calculated fields to build `MenuItemReading`.

- `get_all(restaurant_id : str) -> list[MenuItem]` (an empty list when the restaurant has no items or the menu file does not exist)
- `get_by_id(menu_item_id : str, restaurant_id : str) -> MenuItem | None` (`None` when the item does not exist or belongs to another restaurant)
- `create_menu_item(data : MenuItemWriting, restaurant_id : str, menu_item_id : str) -> MenuItem` (raises `DuplicateMenuItemIdError` when the ID is taken)
- `update_menu_item(data : MenuItemUpdating, menu_item_id : str, restaurant_id : str) -> MenuItem | None`

Reads and writes apply the same storage checks: the file must be a JSON list of objects, every record must be a valid `MenuItem`, and IDs must be unique. Invalid storage raises an error instead of being read or overwritten. Writes hold a shared lock and replace the file atomically.

### M2 design change: one menu item component instead of separate read and write stacks

**Before (M1):** menu items had a read stack (`MenuItemReadRepository`, `MenuItemReadService`, `menu_item_router`) and a write stack (`MenuItemWriteRepository`, `MenuItemWriteService`, `menu_item_write_router`) over the same `menu_items.json`. The two repositories applied different rules to the same file: writes checked the file shape, unique IDs and locked while saving, while reads loaded the file with none of those checks. Reads returned `MenuItem` models and writes returned raw dictionaries, and the two services had separate, conflicting `MenuItemNotFoundError` classes (a missing restaurant was reported as a missing menu item on writes).

**After (M2):** one repository, one service and one router own menu items. Every operation uses the same validation, lock and atomic save, returns `MenuItem`, and raises one set of errors (`RestaurantNotFoundError`, `MenuItemNotFoundError`, `MenuItemUnavailableError`, `InvalidMenuCategoryError`, `MenuItemIdConflictError`). The endpoints, status codes and response shapes are unchanged.

**Why:** cart, checkout and manager menu editing in M2 all depend on menu items, so one place now defines what a valid stored menu item is. A record that a write would refuse can no longer be read, and a record a write saves can always be read back.

`menu_item_read_repository.py` and `menu_item_read_service.py` only re-export the new classes under their old names so open M2 branches keep importing them; remove them once those branches use `MenuItemRepository` and `MenuItemService`.

## Work Split
It is determined on "PAKD Lunch - Milestone 1 Work Split-2.pdf".

## Resources 
https://docs.google.com/document/d/1SfsH6UFzcAXzSDXBK78tc02mLrPjnQTCSqtB13wvoL0/edit?tab=t.0

Placeholder : https://opengameart.org/content/grid-placeholder-texture-templategridalbedopng

scrum\PAKD Lunch - Milestone 1 Work Split-2.pdf
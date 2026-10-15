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

## Menu Item Repository Layer Function Names (In Progress)

Reads live in `menu_item_read_repository` and writes in `menu_item_write_repository`. Repositories return the stored `MenuItem` model; the service layer adds the calculated fields to build `MenuItemReading`.

- `get_all(restaurant_id : str) -> list[MenuItem]` (`MenuItemReadRepository`; an empty list when the restaurant has no items or the menu file does not exist; invalid stored records raise a validation error)
- `get_by_id(menu_item_id : str, restaurant_id : str) -> MenuItem | None` (`MenuItemReadRepository`; `None` when the item does not exist or belongs to another restaurant)
- `create_menu_item(data : MenuItemWriting, restaurant_id :str) -> MenuItemReading`
- `update_menu_item(data : MenuItemUpdating, menu_item_id : str, restaurant_id : str,) -> MenuItemReading | None`

## Work Split
It is determined on "PAKD Lunch - Milestone 1 Work Split-2.pdf".

## Resources 
https://docs.google.com/document/d/1SfsH6UFzcAXzSDXBK78tc02mLrPjnQTCSqtB13wvoL0/edit?tab=t.0

Placeholder : https://opengameart.org/content/grid-placeholder-texture-templategridalbedopng

scrum\PAKD Lunch - Milestone 1 Work Split-2.pdf
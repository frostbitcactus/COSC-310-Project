# M1 API Contract

**Task 1**: Approve endpoint paths, query names, response/error shapes, ID types, and create/update status codes.
**Task 2**: Agree restaurant fields and MenuItemRead fields: id, restaurant_id, name, price, available; specify create/update validation and ID protection.
**Task 3**: Set search/filter, empty-result, partial-update, price, and availability rules; check the provided Figma for M1 fields.

## Task 1: API Endpoints & Status Codes
FastAPI Terminologies:

**GET** : To Read Data

**POST** : To Create Data

**PATCH** : To Update an Existing Data

___
- GET /restaurants
    - Status Code: 200 OK 
    - Search/filter by name and cuisine (make sure it is case-insensitive). Returns an empty list if there is no match
- GET /restaurants/{restaurant_id} 
    - Status Codes:
        - 200 OK
        - 404 Not Found (If the restaurant is not found)

- POST /restaurants
    - Status Codes:
        - 201 Created
        - 422 Unprocessable Content (If the given fields to create a restaurant are invalid)

- PATCH /restaurants/{restaurant_id}
    - Status Codes:
        - 200 OK
        - 404 Not Found (If the restaurant is not found)
        - 422 Unprocessable Content (If the given fields to update a restaurant are invalid)

- GET /restaurants/{restaurant_id}/menu 
    - Status Codes:
        - 200 OK (a list of MenuItemReading, including unavailable items; an existing restaurant with no menu items returns an empty list)
        - 404 Not Found (If the restaurant is not found, including a restaurant ID in the wrong format)

- GET /restaurants/{restaurant_id}/menu/{item_id} 
    - Status Codes: 
        - 200 OK (a single MenuItemReading with the calculated discounted price)
        - 404 Not Found ("Restaurant not found" if the restaurant does not exist; "Menu item not found" if the restaurant has no item with this ID, including an item that belongs to another restaurant)

- POST /restaurants/{restaurant_id}/menu 
    - Status Codes:
        - 201 Created
        - 404 Not Found (If the restaurant is not found)
        - 422 Unprocessable Content (If the given fields to create a menu inside a restaurant are invalid)

- PATCH /restaurants/{restaurant_id}/menu/{item_id} (200 OK / 400 Bad Request / 404 Not Found)
    - Status Codes:
        - 200 OK
        - 404 Not Found (If the menu in the restaurant is not found or If the restaurant is not found or If the item is not found)
        - 422 Unprocessable Content (If the given fields to update an item are invalid)

### Task 1 Resources 
https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status

https://fastapi.tiangolo.com/tutorial/body/#create-your-data-model

## Task 2 : Restaurant Schemas and Menu Item Schema 

The Restaurant should contain three schemas:
    - RestaurantReading
    - RestaurantWriting
    - RestaurantUpdating

The Menu Item should contain three schema:
    - MenuItemReading
    - MenuItemWriting
    - MenuItemUpdating

**Restaurant Base Schema** 

    id: str 
    name: str 
    cuisine: str 
    rating: float 
    review_count: int 
    delivery_time_min: int 
    delivery_time_max: int 
    delivery_fee: float 
    order_min_allowed_to_deliver: int 
    address: str 
    menu_categories: list[str] 

The code block only indicate the expected field that should appear in the JSON. It is up to the developers of P1, P2, P3, P4 to determine what restaurant schemas for **RestaurantReading**, **RestaurantWriting**, **RestaurantUpdating** implements.

**Menu Item Base Schema**

    id: str 
    restaurant_id: str 
    name: str 
    menu_category: str 
    original_price: float = Field(ge=0) 
    description: str 
    discount_fraction: float = Field(default=0, ge=0, le=1) 
    picture_path: Path 
    available: bool = True 

The code block only indicate the expected field that should appear in the JSON. It is up to the developers of P1, P2, P3, P4 to determine what menu item schemas for **MenuItemReading**, **MenuItemWriting**, **MenuItemUpdating** implements.

### Task 2: Resources
https://docs.google.com/document/d/1SfsH6UFzcAXzSDXBK78tc02mLrPjnQTCSqtB13wvoL0/edit?tab=t.0

## Task 3: Set search/filter, empty-result, partial-update, price, and availability rules; check the provided Figma for M1 fields.

**FROM THE SHARED GOOGLE DOCS**:
https://docs.google.com/document/d/1SfsH6UFzcAXzSDXBK78tc02mLrPjnQTCSqtB13wvoL0/edit?tab=t.0

- Each menu item belongs to one category for now.
- Its menu_category must match a category listed in its restaurant’s menu_categories. 
- We’ll do discounted calculations in the service layer and calculate these values rather than 
storing them separately:
    - discounted_price = original_price * (1 - discount_fraction) 
    - is_discounted = discount_fraction > 0 
- These calculated values can be included in the Read schema returned to the frontend. 
    - ID generation in the service Layer 
    ```
    import uuid 
    new_id = str(uuid.uuid4()).replace("-", "")[:15]
    ```
    - Generate a 15-character ID containing letters and numbers without hyphens. 
    - IDs are a type prefix followed by those 15 lowercase hex characters, and the schemas reject any other format (`RESTAURANT_ID_PATTERN` in `app/schemas/restaurant.py`, `MENU_ITEM_ID_PATTERN` in `app/schemas/menu_item.py`):
        - Restaurant IDs: `rest-` + 15 hex characters (e.g. `rest-69dccb8159c94eb`)
        - Menu item IDs: `menu-` + 15 hex characters (e.g. `menu-8bad2fa32f89415`)
        - Create Schema, 
        - Update Schema,
        - Read Schema
    - Restaurant filtering 
    - Support case-insensitive filtering by restaurant name and cuisine. 
- Menu Items copies an existing restaurant id to refer itself belonging to a particular restaurant
- Menu Item generates is own Menu Item IDs.


### Task 3: Resources
https://docs.google.com/document/d/1SfsH6UFzcAXzSDXBK78tc02mLrPjnQTCSqtB13wvoL0/edit?tab=t.0
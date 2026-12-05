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
# M2 Authentication and Permission Contract

Issue #118 : [M2][T01] Agree the identity, role, and permission contract. Owner: P1. All four members approve this section through the PR review.

## Identity
- All users (customers, restaurant managers, admins) are stored in **one** file, `data/users.json`, through **one** repository, `app/repositories/user_repository.py`. The path is configurable with the `USERS_DATA_PATH` environment variable. There is no second user store.
- A user's email is their unique identifier, as agreed in the "Milestone 2 - API Contracts" document. Users have no separate generated ID.
- Emails are unique without regard to case and are stored in lowercase. The repository rejects a second account with the same email, including the email of a deactivated account.
- An email can never be changed once the account exists. Profile updates may change other fields but never `email`.
- Other records (carts, orders) refer to a user by this email, for example in a `customer_id` field that holds the customer's email.
- The email is never placed in a URL. Signed-in users reach their own records through routes such as `/auth/me` and `/customers/me`.

## Stored User Fields
The fields agreed in the "Milestone 2 - API Contracts" document:

    email : str (valid email; unique, lowercase, permanent)
    full_name : str
    phone_number : str (###-###-####)
    address : str
    password_hash : str (Argon2 through pwdlib; the plain password is never stored)
    active : bool
    role : "customer" | "restaurant_manager" | "admin"
    restaurant_id : str | None (only a restaurant manager may have one; one restaurant per manager)

- `password_hash` is never returned by the API. Responses use the safe `UserReading` model.
- `admin` is a valid role so an admin account can exist and sign in. No admin features or extra permissions exist yet in M2.

## Credentials and Token Transport
- `POST /auth/login` takes JSON `{email, password}` and returns a signed access token (JWT, HS256) with its expiry and the signed-in user.
- Clients send the token on protected requests as `Authorization: Bearer <token>`. The `/docs` page has an **Authorize** button that accepts the token.
- The token holds only the user's email and its expiry. On **every** protected request the backend reloads the user from the repository and checks that the account still exists and is active, so old tokens cannot bypass deactivation, and the current role is always used.
- Tokens expire after `AUTH_TOKEN_MINUTES` (default 60). The signing secret is read from `AUTH_SECRET_KEY`; when it is not set, a random secret is generated at startup (tokens stop working after a restart). No secret is committed to the repository.
- Logging out is done by the client discarding its token. There is no server-side session store.

## Endpoints
- POST /auth/register
    - 201 Created (returns `UserReading`; creates an active `customer`)
    - 409 Conflict (email already registered; no record is created)
    - 422 Unprocessable Content (invalid input, or a client tries to send fields such as `role`, `active` or `password_hash`)
- POST /auth/login
    - 200 OK (returns the token, its type, its lifetime in seconds and the `UserReading`)
    - 401 Unauthorized ("Incorrect email or password", without saying which one was wrong)
    - 403 Forbidden (correct password, but the account is deactivated)
    - 422 Unprocessable Content (invalid input)
- GET /auth/me
    - 200 OK (returns the signed-in `UserReading`)
    - 401 Unauthorized (missing, invalid or expired token, unknown user, or deactivated account)

## Shared Dependency (import from `app/routes/auth_router.py`)
- `get_current_user` returns the signed-in, active `UserReading`, or responds 401.
- `get_active_customer`, `get_current_restaurant_manager`, `get_current_admin` do the same and also respond 403 when the signed-in user has a different role.
- Protected routes use these dependencies instead of their own credential checks or temporary headers such as `Current-User-Email`.
- Tests use the shared fake-user helpers in `app/tests/conftest.py` (`fake_user`, `sign_in_as`, `auth_headers`) instead of their own.

## Status Codes for Protected Requests
- 401 Unauthorized: no token, an invalid or expired token, a user that no longer exists, or a deactivated account. The frontend treats any 401 as "signed out".
- 403 Forbidden: a valid, active user whose role or ownership does not allow the action.

## Permission Rules
- Public (no sign-in): `GET /health`, `GET /restaurants`, `GET /restaurants/{restaurant_id}`, `GET /restaurants/{restaurant_id}/menu`, `GET /restaurants/{restaurant_id}/menu/{item_id}`, `POST /auth/register`, `POST /auth/login`.
- Active customer only: profile, cart, checkout and order operations, and only on the customer's own records (another customer's records give 403).
- Active restaurant manager only:
    - Create a restaurant: only a manager who does not have a restaurant yet; the new restaurant becomes theirs.
    - Update a restaurant, or add, update or change the availability of its menu items: only the manager whose `restaurant_id` matches.
    - A manager cannot deactivate a restaurant.
- Admin: signs in only. Admin features and permissions will be agreed in M3.
- Customer self-deactivation is permanent; a deactivated account cannot sign in or use existing tokens.


## M2 Checkout and Order Contract

Owner: P4. Related issues: #120, #175-#179, #181-#183.

- Checkout and order routes use get_active_customer from app/routes/auth_router.py.
- customer_id in saved orders is the signed-in account's permanent lowercase email.
- GET /checkout returns cart_id, customer_id, restaurant_id, purchased item previews, subtotal and total_price.
- POST /checkout returns 201 with the saved Order. The server reads the active cart; client totals are ignored.
- A price change is accepted at the recalculated total. The confirmation displays that saved total.
- The total uses the shared cart pricing functions, including 12% food tax and the restaurant delivery fee.
- An order has order_id (order- plus 15 lowercase hex characters), customer_id, restaurant_id,
  creation_time (UTC), total_price, order_status (initially placed) and a nonempty items list.
- Each purchased item stores item_id, name, quantity and unit_price. These are snapshots, not live menu references.
- Order prices use float in Python and numbers in JSON. Checkout uses the shared pricing helpers
  to round amounts to cents before saving the snapshot.
- GET /orders returns only the signed-in customer's saved records, newest saved record first; no records returns [].
- GET /orders/{order_id} returns 200 for the customer's order, 403 for another customer's order and 404 if missing.
- Protected requests return 401 for missing/rejected credentials and 403 for a wrong role.
- Checkout returns 400 for an invalid/empty cart, unavailable item, invalid quantity or unmet delivery minimum;
  missing menu resources return 404. No order is saved for a validation failure.
- Saving occurs before CartService.close_cart(cart_id). A save error returns 503 without clearing the cart.
- If saving succeeds but closing fails, 503 includes detail.message and detail.order_id. The stored cart_id
  blocks another order for that same cart. There is no atomic transaction across the order and cart files.
- M2 excludes payments, delivery integration, a complete order lifecycle and full multi-process recovery.

The concrete implementation and test evidence are in docs/checkout-design.md. Final release checks must
run against the submitted main commit; earlier branch-local passes do not prove the final submission.

## M3 Delivery Management Contract
**Drivers are managed as delivery resources and are not authenticated application users**

### Issue #265
- https://github.com/frostbitcactus/COSC-310-Project/issues/265

### Delivery Schema
- id : str
- order_id : str
- driver_id : str
- status : str

### Driver Schema
- id : str
- name : str

### Delivery Status
- status : "pending" | "assigned" | "picked_up" | "delivered"

### Endpoints
- Create Delivery
    - Context : Creates a delivery for a ready-for-pick-up order.
    - POST /orders/{order_id}/delivery
        - Response 201 Created
            - id : str
            - order_id : str
            - driver_id : null
            - status : "pending"

        - Response 404 Not Found (Order not found)
        - Response 409 Conflict (Order is not ready_for_pickup)
        - Response 409 Conflict (Active delivery already exists)

- Get Delivery By Order
    - Context : Returns the delivery associated with an order.
    - GET /orders/{order_id}/delivery
        - Response 200 OK
            - id : str
            - order_id : str
            - driver_id : str | null
            - status : str

        - Response 404 Not Found (Order not found)
        - Response 404 Not Found (Delivery not found)

- Get Delivery
    - Context : Returns a delivery by delivery id.
    - GET /deliveries/{delivery_id}
        - Response 200 OK
            - id : str
            - order_id : str
            - driver_id : str | null
            - status : str

        - Response 404 Not Found (Delivery not found)

- Assign a Driver
    - Context : Assigns a driver to a delivery.
    - PATCH /deliveries/{delivery_id}/driver
        - Request
            driver_id : str

        - Response 200 OK
        - Response 404 Not Found (Delivery not found)
        - Response 404 Not Found (Driver not found)
        - Response 409 Conflict (Driver already assigned to another active delivery)

- Update Delivery Status
    - Context : Update Delivery Status
    - PATCH /deliveries/{delivery_id}/status
        - Request 
            status : "picked_up" | "delivered"

        - Response 200 OK
        - Response 404 Not Found (Delivery not found)
        - Response 409 Driver required before pickup
        - Response 409 Conflict (Invalid status transition)

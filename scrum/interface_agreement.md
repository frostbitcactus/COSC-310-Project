# Milestone 2 Shared Interface Agreement
Issue #121 : [M2][T04] Agree interface signatures, test doubles, and file ownership

## P1 Active Customer Lookup
Provides the currently authenticated and active customer.

### Contract
```
get_active_customer() -> Customer
```

### Customer Schema
- email : str 
- full name : str
- phone number : str
- address : str
- active : bool
- role : str


### Possible Failure Condition
- User does not exist
- User is inactive
- User is not authenticated

### Test Double (Mock Implementation)
Fake authenticated customer fixture

## P2 Orderable Menu Item Lookup
Validates that a menu item exists and may be ordered.

### Contract
```
get_orderable_menu_item(restaurant_id : str, menu_item_id : str) -> MenuItemReading
```

### Menu Item Schema 
Refer to **Milestone 1 – First Vertical Slice** tag on `app\schemas\menu_item.py`

### Possible Failure Conditions
- Restaurant does not exist
- Menu Item does not exist
- Menu Item belongs to another restaurant
- Menu Item is not available

### Test Double (Mock Implementation)
Fake menu item fixture

## P2 Restaurant Lookup
Gives a valid restaurant.

### Contract
```
get_restaurant(restaurant_id: str) -> RestaurantReading
```

### Restaurant Schema
Refer to **Milestone 1 – First Vertical Slice** tag on `app\schemas\restaurant.py`

### Test Double (Mock Implementation)
Fake restaurant fixture

## P3 Active Cart Lookup
Provides the Customer's active cart

### Contract
```
get_active_cart(customer_email: str) -> Cart
```

### Cart Schema
id : str
customer_email : str
restaurant_id : str | None
items : list[CartLine]
status : "active" | "closed"

## Cart Line Schema
menu_item_id : str
quantity : int

### Test Double (Mock Implementation)
Fake cart fixture

## P3 Close Cart
Closes an active cart following a successful checkout.

### Contract
```
close_cart(cart_id : str)
```
### Test Double (Mock Implementation)
Fake cart fixture

## P4 Order Creation
Creates an order from an active cart.

Refer to Pull Request # 202

### Contract 
```
create_order(customer_email: str, cart_id: str) -> Order
```

### Order Schema
- order_id : str 
- customer_id : str
- restaurant_id : str
- creation_time : datetime
- total_price : float 
- order_status : str
- items: list[OrderItem]

### Order Item Schema
- name : str
- item_id : str  *menu_item_id*
- quantity : int
- unit_price : float

### Test Double (Mock Implementation)
Fake order fixture

## Agreed Business Rules 
Refer to https://docs.google.com/document/d/1YHC6wqudYtiBPnxXSnFEQi7vznuEtNC7oFDHmr8TzUw/edit?usp=sharing
google drive document titled **Milestone 2 - API Contracts** where the team had discussed the schemas

- Restaurant manager email is associated with exactly one restaurant.
- Customer accounts may deactivate themselves.
- Deactivated customer accounts cannot be reactivated.
- Customer fields cannot be modified after creation.
- Restaurant manager fields cannot be modified after creation.
- Restaurant managers cannot deactivate restaurants.
- Passwords must be stored using Argon2 through pwdlib.

## File Ownership

### P1
- User storage
- Authentication helpers
- Customer schema

### P2
- Restaurant schema
- Menu item schema
- Restaurant/menu repositories

### P3
- Cart schema
- Cart storage
- Shared cart page

### P4
- Order schema
- Order storage
- Checkout flow

## Coordination Rules
Owners refer to P1, P2, P3, P4.

- Owners may modify files within their owned area.
- Interface changes must be communicated to affected owners.
- Shared cart page changes are coordinated through P3.
- Changes to existing Milestone 1 shared files require discussion with affected owners before merging.


# Cart and Pricing Rules

## Money
- All prices are in CAD.
- Use Decimal for monetary calculations.
- Round monetary values to 2 decimal places using normal currency rounding.

## Cart
- Each customer can have one active cart.
- Adding an existing item increases its quantity.
- Customers cannot mix items from different restaurants.
- If a customer tries to add an item from another restaurant, the backend rejects the request and keeps the current cart unchanged.
- Unavailable menu items cannot be added to the cart.

If an item already in the cart becomes unavailable, the item stays in the cart but checkout is blocked until it is removed.

## Pricing
- The backend calculates the cart subtotal.
- Delivery fees come from the restaurant data.
- Minimum delivery amounts are checked against the food subtotal.
- The current item price uses the existing discount rule: effective_price = original_price * (1 - discount_fraction)
- The subtotal is the sum of each item's effective price multiplied by its quantity.
- Tax is 12% of the food subtotal.
- Tax is rounded to 2 decimal places.
- Delivery fees come from the restaurant data.
- Minimum delivery amounts are checked against the food subtotal before tax and delivery fees.
- Meeting the minimum delivery amount does not remove the delivery fee.
- The final total is: total = subtotal + tax + delivery_fee

## M3 authentication error handling — issue #256

This refactor is limited to P1 authentication and shared handler registration.
Before, registration, login and current-user lookup each translated service exceptions
inside the router. Now they let the existing domain exceptions reach handlers in
`app/core/exception_handlers.py`, registered once by `app/main.py`.
For example, duplicate registration previously caught `EmailAlreadyRegistered` in
the router and raised `HTTPException(409, ...)`. The route now calls the service
directly, and the shared handler returns the same 409 detail response.

| Domain error | HTTP response |
| --- | --- |
| `AuthenticationFailed` | 401 with `WWW-Authenticate: Bearer` |
| `AccountInactive` | 403 |
| `EmailAlreadyRegistered` | 409 |

Each handler returns the existing `{"detail": "message"}` body. Role/ownership
HTTP exceptions and request-validation responses keep their current behavior.
Unexpected storage or programming errors are not caught or relabeled as client errors.

A separate FastAPI app using these authentication dependencies must also call
`register_exception_handlers(app)`, as the protected-route test fixture does.
The shared multiple-role helper in #251 is related work, not a runtime prerequisite.
The benefit is one HTTP mapping for each auth domain error; the trade-off is that
apps reusing the dependencies must register the handlers.

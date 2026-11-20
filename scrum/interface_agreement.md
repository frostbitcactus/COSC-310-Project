# Milestone 2 Shared Interface Agreement
Issue #121 : [M2][T04] Agree interface signatures, test doubles, and file ownership

## P1 Active Customer Lookup
Provides the currently authenticated and active customer.

### Contract
```
get_active_customer(user_email : str) -> Customer
```

### Customer Schema
- email : str 
- full name : str
- phone number : str
- address : str
- password hash : str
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
*Defined by P3*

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


## Cart and Pricing Rules
Refer to Pull Request #201 in Github

### Money
- All prices are in CAD.
- Use Decimal for monetary calculations.

### Cart
- Each customer can have one active cart.
- Adding an existing item increases its quantity.
- Customers cannot mix items from different restaurants.

### Pricing
- The backend calculates the cart subtotal.
- Delivery fees come from the restaurant data.
- Minimum delivery amounts are checked against the food subtotal.

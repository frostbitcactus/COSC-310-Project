# Cart and Pricing Rules

## Money
- All prices are in CAD.
- Use float for monetary calculations, following the team's agreed pricing implementation.
- Round monetary values to 2 decimal places using Python's round() function.
- The menu, cart, and checkout must use the same effective price calculation.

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

# Cart and Pricing Rules

## Money
- All prices are in CAD.
- Use Decimal for monetary calculations.

## Cart
- Each customer can have one active cart.
- Adding an existing item increases its quantity.
- Customers cannot mix items from different restaurants.
- If a customer tries to add an item from another restaurant, the backend rejects the request and keeps the current cart unchanged.

## Pricing
- The backend calculates the cart subtotal.
- Delivery fees come from the restaurant data.
- Minimum delivery amounts are checked against the food subtotal.

# Checkout validation and order snapshots

Issues [175](https://github.com/frostbitcactus/COSC-310-Project/issues/175)
and [176](https://github.com/frostbitcactus/COSC-310-Project/issues/176)
introduce a service that checks the active customer, cart, restaurant, and current
menu data. The snapshot function copies the purchased names, IDs, quantities, and
prices and calls the cart totals function supplied during integration. Keeping
these decisions in the service lets us test price and availability changes
without writing order or cart files.

The snapshot test changes the menu after conversion and checks that the original
purchase details stay intact. The checkout tests cover invalid customers and carts,
changes to price and availability, and the restaurant's delivery minimum.

The current implementation uses the recalculated price on the order preview, as
proposed in [issue 120](https://github.com/frostbitcactus/COSC-310-Project/issues/120).
The team still needs to confirm the price change policy before enabling checkout.
Real customer, cart, and totals connections are required before the checkout
endpoint can be verified. Order saving and cart closing are handled in issue 177.

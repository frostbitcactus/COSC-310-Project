# Checkout and orders

Checkout uses the shared authentication dependency from app/routes/auth_router.py.
The authenticated email is lowercased and used as customer_id on carts and orders,
following the November 19 team discussion. The shared authentication token identifies the account by email.

The checkout service reads CartService.get_active_cart(email), retrieves each current
menu item through MenuItemReadService.get_orderable_menu_item, and passes the menu
prices and quantities to the shared cart_pricing functions. The shared menu helper rounds discounted unit prices with
ROUND_HALF_UP. Cart pricing calculates the food subtotal, 12% food tax and
restaurant delivery fee using its shared rounding functions. Checkout converts
the returned amounts to Decimal cents before saving the snapshot. The food
subtotal must meet the restaurant delivery minimum.

The order snapshot copies purchased IDs, names, quantities and unit prices. Read
requests use saved snapshots rather than querying the current menu. Free menu
items and 100% discounts are accepted by the order schemas.

POST /checkout ignores client-supplied totals, rechecks the cart, generates the
order ID and saves the record before calling CartService.close_cart(cart_id). A failed
save returns 503 and preserves the cart. Order writes replace a temporary file
under a process-local lock so failed serialization does not truncate prior orders.

An order also stores its source cart_id internally. If saving succeeds but closing
the cart fails, the API returns 503 with the saved order_id, and the frontend offers
a receipt link. A second checkout against that same cart is rejected. The files
do not form one transaction, and locks cover a single server process. Multiple workers still need a shared transaction or locking design. Checkout holds
the cart repository transaction lock through validation, order save and cart close
to prevent cart edits during checkout in this process.

GET /checkout previews the latest total. The current implementation accepts a
recalculated total at submission, as proposed in issue 120. The confirmation page
shows the final saved total. The team has confirmed this policy.

GET /orders returns only the signed-in customer's orders. GET /orders/{order_id}
returns 404 for a missing order and 403 for another customer's order.

The frontend pages pass Ammaar's apiRequest helper into their handlers to attach
the bearer token. The real cart page links to checkout and order history. Checkout
is hidden for an empty cart or unavailable items. The backend still revalidates
all inputs, prices and availability when the customer submits.

The full-flow test registers and signs in through the real API, reads a menu,
adds through POST /cart/items, reads GET /cart, checks out through POST /checkout,
reopens order storage, and retrieves the saved order. Page route tests verify the
cart links and that all three order pages are served. JavaScript tests cover cart
link visibility and checkout states. A manual browser walkthrough remains useful.

## Integration and verification

The combined verification checkout includes the order workflow branch, current
main, shared authentication from pr 240 and real cart integration from pr 229.
These feature branches still need their reviews and merges before final release.
This verification result is for that combined checkout, not a claim that all
features are already available on main.

A fresh Python environment installed requirements.txt successfully and passed
455 Python tests with one existing TestClient dependency warning. The same
checkout passed 86 JavaScript tests. Tests include failed order serialization
preserving an existing file, concurrent order saves, two concurrent checkout
calls creating one order, and Decimal serialization with shared float totals.

Run Python checks with python -m pytest. Run frontend checks with
node --test frontend/tests/*.test.mjs. Rerun both against the final merged commit
and record that commit and result in docs/milestones/M2.md before tagging.

## Issue status

- 175 has a real shared pricing implementation and a saved snapshot test.
- 176 has customer, cart, menu and delivery-minimum validation with real dependencies.
- 177 has a registered endpoint, saving before cart close, and failure tests.
- 178 connects the real cart page to checkout and order history, with visibility tests.
- 179 traces real authenticated cart HTTP requests through checkout and order reload.
- 181 has registered protected history/detail routes, ownership tests and reload coverage.
- 182 and 183 have confirmation/history pages connected to the real authenticated helper.

## Money values

Order total_price and item unit_price stay Decimal in Python. JSON storage and
responses use decimal strings such as "32.00" so serialization keeps their exact
value. CheckoutPreview uses the same format. The frontend formats these strings
for display without calculating the amount charged.

The workflow PR includes the checkout, confirmation and history branches so its
page and API checks run together. Merge those feature PRs first when preparing main.

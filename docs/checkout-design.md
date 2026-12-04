# Checkout and orders

Checkout uses the shared authentication dependency from app/routes/auth_router.py.
The authenticated email is lowercased and used as customer_id on carts and orders,
following the November 19 team discussion. The shared authentication token identifies the account by email.

Checkout validation runs as named steps, in order: check_customer, check_cart,
check_restaurant, check_items and check_delivery_minimum. Each step raises its own
error and is tested on its own. The checkout service reads CartService.get_active_cart(email), retrieves each current
menu item through MenuItemService.get_orderable_menu_item, and passes the menu
prices and quantities to the shared cart_pricing functions. The shared menu helper rounds discounted unit prices with
ROUND_HALF_UP. Cart pricing calculates the food subtotal, 12% food tax and
restaurant delivery fee using its shared rounding functions. Checkout saves the returned amounts as floats. The food
subtotal must meet the restaurant delivery minimum.

The order snapshot copies purchased IDs, names, quantities and unit prices, plus the
restaurant name, the customer's delivery address, and the subtotal, tax and delivery
fee that make up total_price. Read requests use saved snapshots rather than querying
the current menu, restaurant or customer profile, so later changes do not rewrite past
orders. Checkout always records all five. Orders saved before they existed still load,
with the fields empty (null); their delivery address is never filled in from the
customer's current profile. Free menu
items and 100% discounts are accepted by the order schemas.

POST /checkout ignores client-supplied totals, rechecks the cart, generates the
order ID and saves the record before calling CartService.close_cart(cart_id). A failed
save returns 503 and preserves the cart. Order writes replace a temporary file
under a process-local lock so failed serialization does not truncate prior orders.

An order also stores its source cart_id internally. If saving succeeds but closing
the cart fails, the API returns 503 with the saved order_id, and the frontend offers
a receipt link. Retrying checkout is the compensating step: when the active cart
already has a saved order, checkout closes the cart and returns that order instead
of saving a second one, so a cart-close failure never leaves the customer stuck. The files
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

The authentication, cart, checkout, order and customer/manager integration is now
merged into main. Menu reads and writes use the shared MenuItemService and
MenuItemRepository. The active menu router checks manager ownership before writes;
profile operations use the same user records and bearer dependency as login.

Main commit f1a508e821ec8e03f3caf76397d401ae28679198 passed 503 Python tests
with one existing TestClient dependency warning and 86 JavaScript tests.
The Python environment was created from requirements.txt. Tests include order
save failures, concurrent saves/checkouts, reopened storage, real authenticated
cart-to-order requests, and rejected menu writes preserving stored data.

Run Python checks with python -m pytest. Run frontend checks with
node --test frontend/tests/*.test.mjs. Rerun both against the final submitted
commit and record that commit and result in docs/milestones/M2.md before tagging.

## Issue status

- 175 has a real shared pricing implementation and a saved snapshot test.
- 176 has customer, cart, menu and delivery-minimum validation with real dependencies.
- 177 has a registered endpoint, saving before cart close, and failure tests.
- 178 connects the real cart page to checkout and order history, with visibility tests.
- 179 traces real authenticated cart HTTP requests through checkout and order reload.
- 181 has registered protected history/detail routes, ownership tests and reload coverage.
- 182 and 183 have confirmation/history pages connected to the real authenticated helper.

## Money values

Order total_price, item unit_price and CheckoutPreview amounts use float in Python
and JSON numbers in storage and responses. The shared pricing helpers round
amounts to cents. The frontend formats these values
for display without calculating the amount charged.

The workflow test exercises the merged checkout, confirmation and history
implementation alongside the real shared authentication and cart dependencies.

## Decision receipt: named checkout validation steps (#286)

**Problem.** CheckoutService.preview() checked the customer, cart, restaurant, item
quantities, duplicate lines, item availability and delivery minimum in one long
method, mixed with pricing. A single rule could only be tested by running the whole
checkout, and M3 adds more checkout rules and failure cases on top of it.

**Decision.** preview() now calls five named steps in a fixed order: check_customer,
check_cart, check_restaurant, check_items and check_delivery_minimum, then prices the
order. Each step raises the same InvalidCheckout or menu errors as before, so the API
responses did not change.

**Alternative considered.** Keep one method and only add tests through full checkouts.
That avoids moving code, but each new rule would make the method longer and its tests
slower to set up and harder to read.

**Trade-off.** The steps are public methods on CheckoutService so they can be tested
directly, which makes them part of the service's surface. The order they run in still
lives in preview(), so changing it means editing one place.

**Evidence.** The existing checkout tests in app/tests/checkout_service_test.py,
checkout_endpoint_test.py and order_router_test.py pass unchanged. New focused tests
cover each step, including test_check_customer_requires_an_active_customer,
test_check_cart_rejects_a_missing_or_empty_cart,
test_check_restaurant_rejects_a_cart_without_a_restaurant,
test_check_items_rejects_bad_quantities_and_duplicate_lines and
test_check_delivery_minimum_allows_exactly_the_minimum. Full suite: 524 passed.

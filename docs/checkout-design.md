# Checkout and orders

Checkout uses the shared authentication dependency from app/routes/auth_router.py.
The authenticated email is lowercased and used as customer_id on carts and orders,
following the November 19 team discussion. The account's separate user ID stays in
the authentication token.

The checkout service reads CartRepository.get_active(email), retrieves each current
menu item through MenuItemReadService.get_orderable_menu_item, and passes the menu
prices and quantities to the shared cart_pricing functions. These round cents with
ROUND_HALF_UP and add the 12% food tax and the restaurant delivery fee. The food
subtotal must meet the restaurant delivery minimum.

The order snapshot copies purchased IDs, names, quantities and unit prices. Read
requests use saved snapshots rather than querying the current menu. Free menu
items and 100% discounts are accepted by the order schemas.

POST /checkout ignores client-supplied totals, rechecks the cart, generates the
order ID and saves the record before setting the cart status to closed. A failed
save returns 503 and preserves the cart. Order writes replace a temporary file
under a process-local lock so failed serialization does not truncate prior orders.

An order also stores its source cart_id internally. If saving succeeds but closing
the cart fails, the API returns 503 with the saved order_id, and the frontend offers
a receipt link. A second checkout against that same cart is rejected. The files
do not form one transaction, and locks cover a single server process. Concurrent
cart editing or multiple workers need a shared transaction or locking design.

GET /checkout previews the latest total. The current implementation accepts a
recalculated total at submission, as proposed in issue 120. The confirmation page
shows the final saved total. Team confirmation of this policy is still pending.

GET /orders returns only the signed-in customer's orders. GET /orders/{order_id}
returns 404 for a missing order and 403 for another customer's order.

The frontend pages pass Ammaar's apiRequest helper into their handlers to attach
the bearer token. checkout.html is a working standalone checkout page. Kamso's
cart page is not present in the downloaded branches. Its owner needs to link to
checkout.html or use checkout.js with the same controls before issue 178's final
cart-page acceptance check can pass.

The full-flow test registers and signs in through the real API, reads a menu,
adds through the real CartService and CartRepository, checks out through the API,
reopens order storage, and retrieves the saved order. A cart API and browser cart
page are still needed to repeat every step through HTTP and the UI.

Local dependencies used for integration come from the team branches
feature/m2-auth-request-helper, feature/162-cart-add-rules,
feature/126-cart-pricing-totals, and features/milestone-2/menu_availability.
They require their own reviews before the integrated result can merge into main.

## Verification

The integrated branch passed 389 Python tests with one existing TestClient
dependency warning, plus 61 JavaScript tests. The Python run used the requirements
from Ammaar's authentication branch in an isolated environment. The tests include
failed order serialization preserving an existing file, concurrent order saves,
and two concurrent checkout calls creating one order.

Run Python checks with python -m pytest. Run frontend checks with
node --test frontend/tests/*.test.mjs.

## Issue status

- 175 has a real shared pricing implementation and a saved snapshot test.
- 176 has customer, cart, menu and delivery-minimum validation with real dependencies.
- 177 has a registered endpoint, saving before cart close, and failure tests.
- 178 has its working handler and a standalone checkout page. Inserting the link
  in P3's cart page and checking it there remains pending that page.
- 179 has a real-service workflow test in app/tests/order_workflow_test.py. The
  cart add runs through the real service because a cart API is not yet published.
- 181 has registered protected history/detail routes, ownership tests and reload coverage.
- 182 and 183 have confirmation/history pages connected to the real authenticated helper.

# COSC-310-Project

**Team:** PAKD Lunch

## Requirements

Use Python 3.14. Node.js is needed to run the frontend JavaScript tests.

Check Python with `python3.14 --version` on Mac/Linux or `py -3.14 --version` on Windows.

## Setup

```bash
git clone https://github.com/frostbitcactus/COSC-310-Project.git
cd COSC-310-Project
```

Create and activate a virtual environment from the repository root.

**Mac/Linux:**

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m uvicorn app.main:app --reload
```

- Frontend: http://127.0.0.1:8000/app/
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

The bare http://127.0.0.1:8000/ address returns 404 because no page is registered there.
Stop the server with Ctrl+C. Changes saved to the selected JSON files remain after a restart.

## Customer workflow

1. Open `/app/login.html` and register or sign in as an active customer.
2. Open `/app/`, find a restaurant, and open its menu.
3. Add an available item. The item details page also lets you choose a quantity.
4. Open `/app/cart.html` to view backend totals, change quantities, remove items or clear the cart.
5. Choose Continue to checkout. `/app/checkout.html` previews the current total and lets you place the order.
6. The confirmation page displays the saved order. `/app/order-history.html` lists your own orders.

A cart holds items from one restaurant. To order from another restaurant, clear the existing cart first.
An empty cart or a cart with unavailable items cannot be checked out. The backend checks again on submission.

Checkout accepts the recalculated total if a price changes after the preview. The confirmation shows the amount saved.
The backend ignores totals supplied by the browser, saves the order, and only then closes the cart.

## Authentication

- `POST /auth/register` creates an active customer and returns 201. Duplicate emails return 409 and invalid input returns 422.
- `POST /auth/login` accepts email and password and returns a bearer token and safe user information.
- `GET /auth/me` returns the signed-in account.

Use `Authorization: Bearer <access_token>` on protected requests. In `/docs`, execute login,
copy the access token, then paste it into Authorize. A missing, invalid or expired token,
or a token for a deactivated account, returns 401. A valid account with the wrong role returns 403.
Signing out clears the saved browser session. Passwords are stored as hashes and are never returned by the API.

Demo accounts are in `data/users.json`. These passwords are for the representative demo data only:

- Active customer: `liam.vance.kelowna@gmail.com`, password `Cedar-Forest`.
- Restaurant manager: `noah.lindqvist.yeg@gmail.com`, password `Maple-Harbour`.
- Another active customer: `chloe.macleod.yyc@gmail.com`, password `Prairie-Chinook`.

`AUTH_SECRET_KEY` sets the token-signing secret. Without it, a new secret is generated on startup,
so users must sign in again after restarting. `AUTH_TOKEN_MINUTES` defaults to 60.
Never commit a real secret key. Use the same configured secret if running multiple workers.

## API endpoints

### Restaurants and menus

- `GET /health` checks application health.
- `GET /restaurants` lists restaurants. Optional name and cuisine filters ignore case. No matches returns an empty list.
- `GET /restaurants/{restaurant_id}` returns a restaurant or 404.
- `GET /restaurants/{restaurant_id}/menu` lists its menu, including unavailable items. An empty menu returns an empty list; an unknown restaurant returns 404.
- `GET /restaurants/{restaurant_id}/menu/{item_id}` returns one item. A missing item or wrong restaurant returns 404.
- `POST /restaurants` creates a restaurant and returns 201.
- `PATCH /restaurants/{restaurant_id}` updates supplied fields.
- `POST /restaurants/{restaurant_id}/menu` creates a menu item and returns 201.
- `PATCH /restaurants/{restaurant_id}/menu/{item_id}` updates supplied item fields.

For example, `/restaurants?name=pizza&cuisine=Italian` applies both filters.
Restaurant and menu writes require an active restaurant manager. Managers can update only their own restaurant
and its menu items. A manager without a restaurant can create one, which is then linked to their account.
A manager already linked to a restaurant cannot create another one. Signed-out writes return 401;
a signed-in user with the wrong role or ownership returns 403.

Menu prices cannot be negative. Discount fractions range from 0 to 1, and an item's category must belong to its restaurant.
The service calculates discounted_price and is_discounted for responses. IDs cannot be changed by clients.
Omitted PATCH fields remain unchanged. Explicit nulls in menu updates and invalid field values return 422.

### Customer profile

- `GET /customers/me` returns the signed-in customer's profile.
- `PATCH /customers/me` updates full_name, phone_number and address. Omitted fields stay unchanged.
- `POST /customers/me/deactivate` permanently deactivates the account.

These routes require an active customer. Missing or rejected credentials return 401 and other roles return 403.
Email, role and active cannot be changed through the profile update. Explicit nulls, empty required fields,
invalid phone numbers and protected fields return 422. Phone numbers use the format 250-555-0148.
Deactivation updates the shared users.json record, blocks future login and rejects existing tokens.
Use a disposable registered account when demonstrating deactivation.

### Cart

All cart endpoints use the signed-in customer's identity from the bearer token.

- `GET /cart` returns the active cart and current totals, or 404 if no active cart exists.
- `POST /cart/items` accepts restaurant_id, menu_item_id and quantity, returning 201.
- `PATCH /cart/items/{menu_item_id}` changes quantity. Zero removes the item; positive quantities must be integers from 1 to 50.
- `DELETE /cart/items/{menu_item_id}` removes one item.
- `DELETE /cart` clears the cart and its restaurant association.

Invalid quantities, unavailable or missing items, and attempts to mix restaurants return 422 when adding.
Missing carts or missing cart lines return 404 for editing operations. Rejected requests keep the saved cart unchanged.

### Checkout and orders

- `GET /checkout` previews the cart using current prices and availability.
- `POST /checkout` saves an order and returns 201, then closes the cart.
- `GET /orders` returns only the signed-in customer's orders, newest saved record first. No orders returns an empty list.
- `GET /orders/{order_id}` returns a saved order, 404 for an unknown order, or 403 for another customer's order.

Checkout rejects an invalid cart, unavailable item, invalid quantity or subtotal below the delivery minimum with 400.
A missing menu item returns 404. A failed order save returns 503 and keeps the cart.
If the order saves but closing the cart fails, 503 includes the saved order_id and the page offers its receipt.
Checking out that same cart again is blocked to avoid a duplicate order.

Totals include the current discounted food prices, 12% food tax and the restaurant's delivery fee.
Cart amounts are returned as decimal strings such as "32.00". Checkout and order prices are JSON numbers such as 32.0.
Orders save the purchased item ID, name, quantity and unit price, so later menu changes do not change the saved order.
See `docs/checkout-design.md` for the checkout sequence, evidence and consistency limits.

## Frontend pages

- `/app/` provides restaurant discovery and search.
- `/app/login.html` provides registration, login and logout.
- `/app/restaurant.html?restaurant_id=ID` displays restaurant details.
- `/app/menu.html?restaurant_id=ID` displays its menu.
- `/app/menu-item.html?restaurant_id=ID&item_id=ITEM_ID` displays one item.
- `/app/customer-profile.html` displays and edits the signed-in customer profile and offers account deactivation.
- `/app/cart.html` displays and edits the active cart.
- `/app/checkout.html` previews and submits checkout.
- `/app/order-confirmation.html?order_id=ORDER_ID` displays the saved order.
- `/app/order-history.html` lists the signed-in customer's orders.
- `/app/restaurant_manager_interface.html` links the restaurant and menu management screens.
- `/app/create_restaurant_form.html` and `/app/update_restaurant_form.html` provide restaurant forms.
- `/app/menu-item-form.html?restaurant_id=ID` adds an item; adding `&item_id=ITEM_ID` edits one.

Replace the example IDs with values from the representative JSON files or API responses.
The running API supplies the pages' data. The shared authentication helper attaches the token to protected requests.

## Data and configuration

Representative restaurants, menu items and users are in `data/restaurants.json`, `data/menu_items.json`
and `data/users.json`. Cart and order files are created when the first cart and order are saved.
Customer profile changes and deactivation are saved in the same users.json used for login.
All files contain JSON lists. Customer references use the permanent lowercase email; restaurant, menu,
cart and order records use stable IDs.

Data paths default to files under the project's `data/` directory:

- `RESTAURANTS_DATA_PATH` selects restaurants.json.
- `MENU_ITEMS_DATA_PATH` selects menu_items.json.
- `USERS_DATA_PATH` selects users.json.
- `CART_DATA_PATH` selects carts.json. `CARTS_DATA_PATH` is also supported; CART_DATA_PATH takes priority if both are set.
- `ORDERS_DATA_PATH` selects orders.json.

Set overrides before starting the server. The selected restaurant/menu/user files must contain valid representative records.
Create their parent directories first. Cart and order repositories can create their parent directories and initially missing files.

**Mac/Linux example:**

```bash
export ORDERS_DATA_PATH="/absolute/path/demo/orders.json"
export CART_DATA_PATH="/absolute/path/demo/carts.json"
python -m uvicorn app.main:app --reload
```

**Windows PowerShell example:**

```powershell
$env:ORDERS_DATA_PATH = "C:\path\demo\orders.json"
$env:CART_DATA_PATH = "C:\path\demo\carts.json"
python -m uvicorn app.main:app --reload
```

Use isolated copies for demo changes you do not want saved to the representative data.
Tests select temporary data automatically.

## Run the tests

From the repository root, with the virtual environment active:

```bash
python -m pytest
```

The server does not need to be running. Python tests are under `app/tests/` and use isolated data.
Run the frontend JavaScript tests with Node.js:

```bash
node --test frontend/tests/*.test.mjs
```

Run the checkout workflow on its own with:

```bash
python -m pytest app/tests/order_workflow_test.py
```

GitHub Actions runs the Python suite on pull requests and pushes to main.
Record the final test result from the submitted commit in `docs/milestones/M2.md`.

## Repository structure

- `app/main.py` creates FastAPI, registers routes and serves the frontend.
- `app/routes/` handles HTTP requests and responses.
- `app/services/` owns business rules, shared calculations, manager permissions and checkout coordination.
- `app/services/menu_item_service.py` and `app/repositories/menu_item_repository.py` handle both menu reads and writes.
- `app/repositories/` loads and saves JSON records.
- `app/schemas/` defines request, stored and response models.
- `app/core/` holds data paths and authentication settings.
- `app/tests/` contains the Python tests.
- `frontend/` contains HTML, CSS and JavaScript; `frontend/tests/` contains its automated tests.
- `data/` contains representative JSON records and image assets.
- `docs/` contains milestone documentation, provenance and validation evidence.
- `scrum/` contains the team agreement, API/storage contracts and project records.


## M3 order lifecycle (local branch)

The local P2 implementation adds manager order progress and eligible cancellation. Managers can open
`/app/order-queue.html` from the manager page; customers can cancel placed orders from history or confirmation.
Status pages refresh every 15 seconds while visible. The backend checks role, ownership and current status on every action.

- `PATCH /orders/{order_id}/status`: manager/admin advances status, with JSON `{"order_status":"accepted"}`.
- `POST /orders/{order_id}/cancel`: cancel within the permitted window; no body.
- `GET /restaurants/{restaurant_id}/orders`: owning manager/admin queue.
- `GET /admin/orders`: admin order listing.
- `GET /orders/{order_id}`: owning customer/manager or admin; `GET /orders` remains customer history.

The proposed flow is placed -> accepted -> preparing -> ready_for_pickup -> out_for_delivery -> delivered.
Delivery steps require internal delivery integration; the public PATCH cannot mark an order delivered.
Old confirmed orders remain readable. Customers cancel only placed orders; manager/admin cancellation also permits accepted.
Invalid transitions return 409; failed status writes return 503. Delivered/cancelled orders cannot change.

See [P2 implementation and integration notes](docs/milestone3/P2-order-lifecycle.md).
The official M3 requirements have been checked. This branch is not a complete M3 release: delivery recovery, historical snapshot/report integration and clean Docker deployment still need combined verification.

## Frontend Docker image

Build the frontend image from the repository root:

```bash
docker build --platform linux/amd64 -f docs/milestone3/Dockerfile.frontend -t pakd-lunch-frontend:m3 .
```

This image serves the existing pages at `/app/`. Other paths are forwarded to
`backend:8000`, preserving API paths, query parameters and authentication headers.
The application uses the same browser origin, so the JavaScript API URLs do not change.
This also forwards future delivery/reporting paths when the backend adds them.

With `pakd-lunch-backend:m3` already built from PR #264, run both images:

```bash
docker network create pakd-m3
docker run --detach --rm --name pakd-backend --network pakd-m3 --network-alias backend -e AUTH_SECRET_KEY=pakd-lunch-local-demo-key pakd-lunch-backend:m3
docker run --rm --network pakd-m3 -p 8080:80 pakd-lunch-frontend:m3
```

Open http://localhost:8080/app/ or http://localhost:8080/docs. The backend must be
running before nginx starts. The example key is for local demonstration only.
After stopping the frontend, stop the test backend with `docker stop pakd-backend`
and remove the unused test network with `docker network rm pakd-m3`.
Persistent Compose configuration is available below and in `docs/milestone3/compose.yaml`.

## Backend Docker image

Build from the repository root:

```bash
docker build --platform linux/amd64 -f docs/milestone3/Dockerfile.backend -t pakd-lunch-backend:m3 .
docker run --rm -p 8000:8000 -e AUTH_SECRET_KEY=pakd-lunch-local-demo-key pakd-lunch-backend:m3
```

Open http://localhost:8000/health, http://localhost:8000/docs or http://localhost:8000/app/.
The image uses the pinned Python dependencies and runs one Uvicorn process as a non-root user.
It includes representative tracked data, not local carts/orders or personal files.
This standalone run is a packaging check: container changes are temporary. Persistent Compose
configuration, the separate frontend image and the assessed release have their own M3 tasks.
The example signing key is for local demonstration only.

Run the Python suite in the image with:

```bash
docker run --rm pakd-lunch-backend:m3 python -m pytest app/tests -q --tb=short -p no:cacheprovider
```

For the complete assessment walkthrough, demo credentials and recorded release checks, see [Milestone 3 deployment and assessment](docs/milestone3/README.md).

## Persistent Docker Compose setup

For development, rebuild both images from the repository root before starting this configuration:

```bash
docker build --platform linux/amd64 -f docs/milestone3/Dockerfile.backend -t pakd-lunch-backend:m3 .
docker build --platform linux/amd64 -f docs/milestone3/Dockerfile.frontend -t pakd-lunch-frontend:m3 .
```

For assessment, load the final archives supplied by task #260 instead; they are not published by this task:

```bash
docker load -i backend-m3.tar
docker load -i frontend-m3.tar
```

With the matching images already present, start without rebuilding or downloading images:

```bash
docker compose -f docs/milestone3/compose.yaml up --no-build -d --wait
```

Open http://localhost:8080/app/ or http://localhost:8080/docs. Set PAKD_PORT before starting to use another local port. Compose starts initialization first, waits for the backend image's healthcheck, then starts nginx.

The named data volume holds all seven JSON stores and delivery-recovery records. Initialization copies each missing JSON file from the image's seed-data directory, or creates an empty list when no seed exists; existing files are never replaced. Saved profiles, carts and orders survive restart and normal down/up. The backend runs as appuser.

Compose uses the stable local demonstration signing key shown above unless AUTH_SECRET_KEY is set. Keep that value unchanged between starts so existing tokens remain valid until expiry; changing it invalidates old tokens. Both JSON stores and tokens are tested through real requests.

Stop with `docker compose -f docs/milestone3/compose.yaml down`; omit volume-removal options to keep saved data. Demo data is packaged by #255; the assessment and final archive status are recorded in `docs/milestone3/README.md` and #260.

## Milestone 3 demonstration data

The backend image packages the seven JSON files in `docs/milestone3/demo-data/`. They use the existing restaurant/menu/driver IDs, include purchase snapshots and closed source carts, and leave the repository's `data/` files untouched. Fresh image storage uses these records; existing Compose volumes and their accounts are not overwritten.

| Role | Email | Password | Restaurant |
| --- | --- | --- | --- |
| Customer | liam.vance.kelowna@gmail.com | Cedar-Forest | Own orders |
| Customer | chloe.macleod.yyc@gmail.com | Prairie-Chinook | Own orders |
| Manager | noah.lindqvist.yeg@gmail.com | Maple-Harbour | Mama Rosa's Pizza |
| Manager | maya.deschamps.bc@gmail.com | Coastal-Rain | Rosa's Pasta |
| Admin | pakd.admin@example.com | Summit-Admin | Both restaurants and reports |

Use a fresh project name for the documented demo dataset, after building or loading the images:

```bash
docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml up --no-build -d --wait
```

Open http://localhost:8080/app/ or http://localhost:8080/docs. Reusing this project preserves later demo changes; a different project name creates independent storage. Do not remove an existing volume merely to update its seed data.

The initial data contains six orders: delivered orders `order-000000000000001` and `order-000000000000002`, cancelled `order-000000000000003`, ready-for-pickup `order-000000000000004`, placed `order-000000000000005` and preparing `order-000000000000006`. Maya can assign a driver to pending `delivery-000000000000004`; Liam can cancel his placed order. There are three drivers with no active assignments.

Initial delivered revenue is 47.34 for Rosa's Pasta and 32.00 for Mama Rosa's Pizza; cancelled revenue is excluded. Top-item quantities are six Tagliatelle Bolognese and four Margherita Pizza. New checkout orders use current prices and the customer's current address, while each seeded order keeps its saved name, address and price breakdown. Final assessed image/commit evidence and the five-scenario walkthrough belong to #259/#260.

The [Milestone 3 image handoff](docs/milestone3/release-images.md) records exported archive checksums, image revisions and final download/publication checks for #260.

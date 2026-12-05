# Milestone 3 deployment and assessment

## Release status

Task #259 verified the integrated candidate at commit `e12762f15e055d1ab04ef0e7eb86f850f6075dfa` on December 4, 2026. This includes demo-data PR #306 and delivery-address correction PR #308. PR #308 is now merged. The application, dependencies, frontend, demo data and deployment configuration exactly match integrated main `769659c4c6c234e63a3b8ed9b003fcb15a3cd6fd`. Final sign-off waits for the assessment PR review. Task #260 supplies the final archives, checksums and assessed commit. The existing `m3-release` draft is not a published download.

## Start from supplied images

Install and start Docker Desktop with Linux containers and Docker Compose available. Download `backend-m3.tar`, `frontend-m3.tar` and this repository's matching `docs/milestone3/compose.yaml` from the final release. The private repository requires access for each instructor/TA account. No Python, Node, dependency installation or source edits are needed to run the supplied images.

From the repository root, with both archives in the current directory:

```bash
docker load -i backend-m3.tar
docker load -i frontend-m3.tar
docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml up --no-build -d --wait
```

Alternatively, place `compose.yaml` next to the archives and use `-f compose.yaml`. The file has no source mounts or build steps. The required image tags are `pakd-lunch-backend:m3` and `pakd-lunch-frontend:m3`, both `linux/amd64`.

Open http://localhost:8080/app/ and http://localhost:8080/docs. Use `docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml ps` to inspect startup. Initialization must exit successfully and the backend must be healthy before the frontend starts. If port 8080 is occupied, set `PAKD_PORT` to another free port before starting (PowerShell: `$env:PAKD_PORT='8081'`; Bash: `export PAKD_PORT=8081`).

Compose uses `AUTH_SECRET_KEY=pakd-lunch-local-demo-key` for the local class demonstration unless overridden. Keep the same key between starts to preserve existing tokens until expiry. The backend runs as `appuser`; nginx serves static pages and proxies API calls to the internal backend. Only the frontend port is published on localhost.

## Demo accounts and data

| Role | Email | Password | Access |
| --- | --- | --- | --- |
| Customer | liam.vance.kelowna@gmail.com | Cedar-Forest | Own profile, cart and orders |
| Customer | chloe.macleod.yyc@gmail.com | Prairie-Chinook | Own profile, cart and orders |
| Manager | noah.lindqvist.yeg@gmail.com | Maple-Harbour | Mama Rosa's Pizza |
| Manager | maya.deschamps.bc@gmail.com | Coastal-Rain | Rosa's Pasta |
| Admin | pakd.admin@example.com | Summit-Admin | Both restaurants, delivery details and reports |

The seven seed files are in [demo-data](demo-data/). A new Compose project receives five accounts, two restaurants, two menu items, six order snapshots, six closed carts, three drivers and three deliveries. Existing volumes retain their accounts and records; initialization only fills missing files. Use a different project name for an independent fresh demonstration rather than removing saved volumes.

Initial order IDs end in `001`/`002` (delivered), `003` (cancelled), `004` (ready for pickup), `005` (placed) and `006` (preparing), all prefixed `order-000000000000`. Maya can complete `delivery-000000000000004`; Liam can cancel `order-000000000000005`.

Initial delivered revenue is **47.34** for Rosa's Pasta and **32.00** for Mama Rosa's Pizza. Top quantities are **6** Tagliatelle Bolognese and **4** Margherita Pizza, excluding the cancelled order. Counts total **6 orders**, including **2 delivered**.

## Five scenario walkthrough

Use the browser for the normal workflow. For precise negative checks, use `/docs`: call `POST /auth/login`, copy its `access_token`, click **Authorize** and enter that token. Change the authorized account when changing roles. Use fresh data for these starting totals.

1. **Complete an order.** Sign in as Liam, open Mama Rosa's Pizza and add two Margherita Pizzas. Cart/checkout total is **32.00**: subtotal 25.90 + tax 3.11 + delivery 2.99. Complete checkout. Sign in as Noah, open `/app/order-queue.html` and advance the new order through accepted, preparing and ready for pickup. Open `/app/delivery-management.html`, assign an available driver, pick up and complete it. Confirm the customer history shows delivered. Sign in as admin and open `/app/reports.html`: Mama Rosa's delivered revenue is now **64.00**.
2. **Unavailable item.** As Chloe, add two Margherita Pizzas before the manager changes availability. As Noah, `PATCH /restaurants/rest-69dccb8159c94eb/menu/menu-8bad2fa32f89415` with `{"available":false}`. Chloe's `POST /checkout` must return **400**, retain the active cart and create no order. Restore `{"available":true}` as Noah.
3. **Changed price.** With Chloe's retained cart, Noah updates that same item with `{"original_price":20,"discount_fraction":0}`. Chloe's cart and new checkout must use unit price **20.00** and total **47.79**. Restore `{"original_price":18.5,"discount_fraction":0.3}` afterward. Previously saved orders retain their original prices.
4. **Changed address.** Record the address saved on Liam's first order (A). Update his profile to a different address (B), then place another two-pizza order. The new order must store B; the original order and its `GET /deliveries/{delivery_id}/customer` response for Noah must still show A. This delivery-contact check includes the correction merged in #308.
5. **Cancellation and invalid transitions.** Liam cancels the new placed order with `POST /orders/{order_id}/cancel` (**200**). Noah cannot reopen it with `PATCH /orders/{order_id}/status` and `{"order_status":"accepted"}` (**409**). Liam cannot cancel the delivered order (**409**). Both rejected requests leave stored data unchanged.

Direct pages: `/app/customer-profile.html`, `/app/order-history.html`, `/app/order-queue.html`, `/app/delivery-management.html` and `/app/reports.html`. Reports require an admin login; use the direct reports URL if it is absent from the current navigation.

## Persistence and failure checks

```bash
docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml restart backend frontend
docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml down
docker compose -p pakd-lunch-m3-demo -f docs/milestone3/compose.yaml up --no-build -d --wait
```

After each operation, confirm the changed profile, active cart and saved order history are retained. Normal `down` preserves the named data volume; volume-removal options discard saved data and are not part of this walkthrough. Reusing the same signing key preserves unexpired tokens.

The assessment used an isolated volume and temporarily made its data directory read-only. Checkout returned **503**, created no partial order and preserved all seven JSON file hashes, including the active cart. Write permissions were restored immediately. Automated injected-save and retry tests also cover this behavior; do not change permissions on an existing demonstration volume just to rerun the assessment.

## Recorded verification

| Check | Actual result |
| --- | --- |
| Packaged backend suite | **1,102 passed**, one existing dependency deprecation warning |
| Frontend suite | **100 passed** |
| All five packaged account logins | Passed against the running Compose stack |
| Five required scenarios | Passed through the nginx-proxied HTTP API |
| Browser workflow | Customer checkout, manager progression, assignment/pickup/completion and admin reports passed on the packaged demo data |
| Export/load | Both candidate archives loaded successfully; image tags/platform matched |
| Fresh Compose startup | New project/volume; repeated using only Compose beside the archives; `up --no-build -d --wait`, no source mounts or dependency installation |
| Backend health and identity | `/health` returned `{"status":"ok"}`; backend healthy; UID1000 `appuser` |
| Restart and normal down/up | All seven JSON SHA256 hashes identical; profile, active cart, history and original token retained |
| Authorization | Anonymous order access401; customer driver access403; manager reports403; other-restaurant manager order access403 |
| Read-only reports | All three report endpoints left every JSON store unchanged |
| Real persistence failure | Checkout503; every JSON store unchanged; active cart retained |

Commands run from the tested source:

```bash
docker run --rm pakd-lunch-backend:m3 python -m pytest app/tests -q --tb=short -p no:cacheprovider
node --test frontend/tests/*.test.mjs
git diff --check
```

Candidate archive identities (not final published downloads):

| File | Bytes | SHA256 |
| --- | ---: | --- |
| backend-m3.tar | 56860160 | `e18913fd90a888bd2086e1b3468f6677cac29c69d496e8a5bba14ff246092ec4` |
| frontend-m3.tar | 28617728 | `ccb4e4d45d4a1b9d631d0c29b50690410886e4f7047e4ce2054b1f02aea626df` |

The candidate backend image ID is `sha256:7215208f0f0fdb4ae022957b2f891af4e6def3961a5bca2138693684216fc1c6`; frontend is `sha256:b07a6160a3057c3fe5fc285b1dbd7ed5a5b7a890b447d7dc626dc07441c86f24`.

## Known limitations

The JSON persistence design uses one backend process, safe file replacement and compensating order restoration for failed delivery writes. It does not provide a database transaction across files. If restoration also fails, the API reports the failure and saves a delivery recovery record for investigation. Some existing pages display a decorative logo with incorrect character encoding. Reports remain accessible by their direct URL.

## Final release gate

The tested application/configuration tree matches integrated main after #308. Before task #260 publishes anything, this assessment PR needs the required team review and integration. Compare the final application/configuration tree with this tested candidate, repeat affected checks if it changes, then record the final approved source SHA and exact archive checksums/download links. Teacher/TA access must be checked with their own GitHub accounts; an author-authenticated check does not prove that access. Publishing or moving the assessed tag requires Kamso's approval.

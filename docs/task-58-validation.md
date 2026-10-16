# Issue #58: validation

Checked locally on Python 3.14.7 on 2026-10-10.

`python -m pytest -q`

125 passed, 1 existing TestClient dependency warning.

Tests use temporary restaurant and menu files. They cover valid requests, rejected inputs, missing resources, category membership, stored data preservation, and calculated response prices.

The creation form also successfully submitted to the real local backend. The edit form still needs the menu-item GET route to prefill its fields. PATCH itself is tested through the real FastAPI routes.

## October 14 branch update

Prepared against main at 91660caa. `python -m pytest -q`: 155 passed, 1 existing dependency warning.

## October 15 integration update

Prepared against main at de1a3f9f. 174 Python tests passed, 1 existing dependency warning. Both menu read and write routers are preserved where applicable.

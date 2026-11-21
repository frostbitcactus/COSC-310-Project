import json

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.tests.menu_write_fixtures import (
    ITEM_ID, MANAGER_EMAIL, OTHER_REST_ID, REST_ID, isolated_menu_data, item_payload,
)


@pytest.mark.parametrize("method", ["post", "patch"])
@pytest.mark.parametrize("identity,status", [
    ("signed_out", 401),
    ("spoofed_header", 401),
    ("customer", 403),
    ("admin", 403),
    ("wrong_manager", 403),
    ("inactive_manager", 401),
])
def test_menu_writes_require_active_owning_manager_without_changing_storage(
    isolated_menu_data, item_payload, users_path, auth_headers, method, identity, status,
):
    _, menu = isolated_menu_data
    headers = {}
    if identity == "spoofed_header":
        headers = {"Current-User-Email": MANAGER_EMAIL}
    elif identity == "customer":
        headers = auth_headers("liam.vance.kelowna@gmail.com")
    elif identity == "admin":
        headers = auth_headers("pakd.admin@example.com")
    elif identity in ("wrong_manager", "inactive_manager"):
        headers = auth_headers(MANAGER_EMAIL)
        users = json.loads(users_path.read_text())
        manager = next(user for user in users if user["email"] == MANAGER_EMAIL)
        if identity == "wrong_manager":
            manager["restaurant_id"] = OTHER_REST_ID
        else:
            manager["active"] = False
        users_path.write_text(json.dumps(users))

    before = menu.read_bytes()
    url = f"/restaurants/{REST_ID}/menu"
    payload = item_payload
    if method == "patch":
        url += f"/{ITEM_ID}"
        payload = {"description": "Attempted unauthorized update"}
    response = TestClient(app).request(method, url, headers=headers, json=payload)

    assert response.status_code == status
    assert menu.read_bytes() == before


@pytest.mark.parametrize("method", ["post", "patch"])
def test_owning_manager_can_save_menu_changes(
    isolated_menu_data, item_payload, auth_headers, method,
):
    _, menu = isolated_menu_data
    url = f"/restaurants/{REST_ID}/menu"
    payload = item_payload
    if method == "patch":
        url += f"/{ITEM_ID}"
        payload = {"description": "Saved by the owning manager"}
    response = TestClient(app).request(
        method, url, headers=auth_headers(MANAGER_EMAIL), json=payload,
    )

    assert response.status_code == (201 if method == "post" else 200)
    saved = next(record for record in json.loads(menu.read_text()) if record["id"] == response.json()["id"])
    assert saved["restaurant_id"] == REST_ID
    assert saved["description"] == payload["description"]


def test_menu_reads_remain_public(isolated_menu_data):
    client = TestClient(app)
    assert client.get(f"/restaurants/{REST_ID}/menu").status_code == 200
    assert client.get(f"/restaurants/{REST_ID}/menu/{ITEM_ID}").status_code == 200

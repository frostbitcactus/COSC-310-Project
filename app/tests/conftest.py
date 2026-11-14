import json

import pytest
from fastapi.testclient import TestClient
from pwdlib import PasswordHash

from app.main import app
from app.routes.auth_router import get_current_user
from app.schemas.users import UserReading


MENU_ITEM_RECORDS: list[dict] = [
    {
        "id": "menu-8bad2fa32f89415",
        "restaurant_id": "rest-69dccb8159c94eb",
        "name": "Margherita Pizza",
        "menu_category": "Pizza",
        "original_price": 18.50,
        "description": "Tomato sauce, mozzarella, and basil",
        "discount_fraction": 0.3,
        "picture_path": "images/placeholder.png",
        "available": True,
    },
    {
        "id": "menu-ac06ed8937a24f5",
        "restaurant_id": "rest-12512ce6e8ed402",
        "name": "Spaghetti and Meatballs",
        "menu_category": "Pasta",
        "original_price": 22.00,
        "description": "Spaghetti, beef meatballs, tomato sauce, and parmesan",
        "discount_fraction": 0.1,
        "picture_path": "images/placeholder.png",
        "available": True,
    },
]


@pytest.fixture
def menu_item_records() -> list[dict]:
    return [dict(record) for record in MENU_ITEM_RECORDS]


@pytest.fixture
def menu_item_record(menu_item_records) -> dict:
    return menu_item_records[0]


EMPTY_MENU_RESTAURANT_ID = "rest-0a1b2c3d4e5f607"


def _restaurant_record(restaurant_id: str, name: str) -> dict:
    return {
        "id": restaurant_id,
        "name": name,
        "cuisine": "Italian",
        "rating": 4.5,
        "review_count": 100,
        "delivery_time_min": 20,
        "delivery_time_max": 30,
        "delivery_fee": 2.99,
        "order_min_allowed_to_deliver": 15,
        "address": "901 Columbus Ave, San Francisco, CA 94133",
        "menu_categories": ["Pizza", "Pasta", "Dessert", "Starters"],
    }


RESTAURANT_RECORDS: list[dict] = [
    _restaurant_record("rest-69dccb8159c94eb", "Mama Rosa's Pizza"),
    _restaurant_record("rest-12512ce6e8ed402", "Rosa's Pasta"),
    _restaurant_record(EMPTY_MENU_RESTAURANT_ID, "Empty Kitchen"),
]


@pytest.fixture
def write_json():
    def write(path, records) -> None:
        with open(path, "w") as file:
            json.dump(records, file)

    return write


@pytest.fixture
def empty_menu_restaurant_id() -> str:
    return EMPTY_MENU_RESTAURANT_ID


@pytest.fixture
def menu_path(tmp_path, menu_item_records, write_json):
    path = tmp_path / "menu_items.json"
    write_json(path, menu_item_records)
    return path


@pytest.fixture
def restaurants_path(tmp_path, write_json):
    path = tmp_path / "restaurants.json"
    write_json(path, [dict(record) for record in RESTAURANT_RECORDS])
    return path


USER_PASSWORDS: dict[str, str] = {
    "user-0c1a2b3c4d5e6f7": "Cedar-Forest",
    "user-1d2e3f4a5b6c7d8": "Prairie-Chinook",
    "user-2e3f4a5b6c7d8e9": "Maple-Harbour",
    "user-3f4a5b6c7d8e9f0": "Summit-Admin",
}


def _user_record(user_id: str, email: str, full_name: str, role: str,
                 restaurant_id: str | None = None, active: bool = True) -> dict:
    return {
        "id": user_id,
        "email": email,
        "full_name": full_name,
        "phone_number": "250-555-0148",
        "address": "1420 Lakeshore Rd, Kelowna, BC V1W 3G4",
        "password_hash": PasswordHash.recommended().hash(USER_PASSWORDS[user_id]),
        "active": active,
        "role": role,
        "restaurant_id": restaurant_id,
    }


USER_RECORDS: list[dict] = [
    _user_record("user-0c1a2b3c4d5e6f7", "liam.vance.kelowna@gmail.com", "Liam Vance", "customer"),
    _user_record("user-1d2e3f4a5b6c7d8", "chloe.macleod.yyc@gmail.com", "Chloe MacLeod", "customer", active=False),
    _user_record("user-2e3f4a5b6c7d8e9", "noah.lindqvist.yeg@gmail.com", "Noah Lindqvist",
                 "restaurant_manager", restaurant_id="rest-69dccb8159c94eb"),
    _user_record("user-3f4a5b6c7d8e9f0", "pakd.admin@example.com", "PAKD Admin", "admin"),
]


@pytest.fixture
def user_records() -> list[dict]:
    return [dict(record) for record in USER_RECORDS]


@pytest.fixture
def users_path(tmp_path, user_records, write_json, monkeypatch):
    path = tmp_path / "users.json"
    write_json(path, user_records)
    monkeypatch.setenv("USERS_DATA_PATH", str(path))
    return path


@pytest.fixture
def fake_user():
    def build(role: str = "customer", **overrides) -> UserReading:
        fields = {
            "id": "user-fa4e00000000001",
            "email": f"fake.{role}@example.com",
            "full_name": f"Fake {role}",
            "phone_number": "250-555-0101",
            "address": "1 Test St, Kelowna, BC",
            "active": True,
            "role": role,
            "restaurant_id": "rest-69dccb8159c94eb" if role == "restaurant_manager" else None,
        }
        return UserReading(**{**fields, **overrides})

    return build


@pytest.fixture
def sign_in_as():
    def sign_in(user: UserReading) -> UserReading:
        app.dependency_overrides[get_current_user] = lambda: user
        return user

    yield sign_in
    app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def auth_headers(users_path, user_records):
    passwords = {record["email"]: USER_PASSWORDS[record["id"]] for record in user_records}

    def headers_for(email: str) -> dict[str, str]:
        response = TestClient(app).post("/auth/login", json={"email": email, "password": passwords[email]})
        assert response.status_code == 200, response.text
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return headers_for

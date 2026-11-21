import json, pytest
from pwdlib import PasswordHash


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

def _convert_password_to_password_hash(password : str) -> str:
    password_hash : PasswordHash = PasswordHash.recommended()
    return password_hash.hash(password)

def _restaurant_manager_record(restaurant_manager_email: str, name : str, phone_number : str, address : str, password : str, restaurant_id : str) -> dict:
    return {
    "email" : restaurant_manager_email,
    "full_name" : name,
    "phone_number" : phone_number,
    "address" : address,
    "password_hash" : _convert_password_to_password_hash(password),
    "active" : True,
    "role" : "restaurant_manager",
    "restaurant_id" : restaurant_id 
}

RESTAURANT_MANAGER_RECORDS: list[dict] = [
    _restaurant_manager_record("noah.lindqvist.yeg@gmail.com", "Noah Lindqvist", "780-555-0136", "10420 Jasper Ave NW, Edmonton, AB T5J 1Z3", "River-Valley-Bison", "rest-69dccb8159c94eb"),
    _restaurant_manager_record("maya.deschamps.bc@gmail.com", "Maya Deschamps", "236-555-0181", "345 Victoria St, Kamloops, BC V2C 2A3", "Pine-Canyon-Eagle", "rest-12512ce6e8ed402")
]

def _customer_record(customer_email: str, name : str, phone_number : str, address : str, password : str) -> dict:
    return {
        "email" : customer_email,
        "full_name" : name,
        "phone_number" : phone_number,
        "address" : address,
        "password_hash" : _convert_password_to_password_hash(password),
        "active" : True,
        "role" : "customer" 
    }

CUSTOMER_RECORDS : list[dict] = [
    _customer_record("liam.vance.kelowna@gmail.com", "Liam Vance", "250-555-0148", "1420 Lakeshore Rd, Kelowna, BC V1W 3G4", "Cedar-Forest"),
    _customer_record("chloe.macleod.yyc@gmail.com", "Chloe MacLeod", "403-555-0192", "815 17th Ave SW, Calgary, AB T2T 0A1", "Prairie-Chinook"),
    _customer_record("marcus.chen.vic@gmail.com", "Marcus Chen", "778-555-0174", "642 Gorge Rd E, Victoria, BC V8T 2W6", "Ocean-Ferry")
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

@pytest.fixture
def customers_path(tmp_path, write_json):
    path = tmp_path / "customers.json"
    write_json(path, [dict(record) for record in CUSTOMER_RECORDS])
    return path

@pytest.fixture
def restaurant_managers_path(tmp_path, write_json):
    path = tmp_path / "restaurant_managers.json"
    write_json(path, [dict(record) for record in RESTAURANT_MANAGER_RECORDS])
    return path


USER_PASSWORDS: dict[str, str] = {
    "liam.vance.kelowna@gmail.com": "Cedar-Forest",
    "chloe.macleod.yyc@gmail.com": "Prairie-Chinook",
    "noah.lindqvist.yeg@gmail.com": "Maple-Harbour",
    "pakd.admin@example.com": "Summit-Admin",
}


def _user_record(email: str, full_name: str, role: str,
                 restaurant_id: str | None = None, active: bool = True) -> dict:
    return {
        "email": email,
        "full_name": full_name,
        "phone_number": "250-555-0148",
        "address": "1420 Lakeshore Rd, Kelowna, BC V1W 3G4",
        "password_hash": PasswordHash.recommended().hash(USER_PASSWORDS[email]),
        "active": active,
        "role": role,
        "restaurant_id": restaurant_id,
    }


USER_RECORDS: list[dict] = [
    _user_record("liam.vance.kelowna@gmail.com", "Liam Vance", "customer"),
    _user_record("chloe.macleod.yyc@gmail.com", "Chloe MacLeod", "customer", active=False),
    _user_record("noah.lindqvist.yeg@gmail.com", "Noah Lindqvist",
                 "restaurant_manager", restaurant_id="rest-69dccb8159c94eb"),
    _user_record("pakd.admin@example.com", "PAKD Admin", "admin"),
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

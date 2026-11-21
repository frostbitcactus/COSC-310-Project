import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def get_restaurants_path() -> Path:
    configured_path = os.getenv("RESTAURANTS_DATA_PATH") 
    if configured_path:
        return Path(configured_path).expanduser().resolve()

    return PROJECT_ROOT / "data" / "restaurants.json"

def get_menu_items_path() -> Path:
    configured_path = os.getenv("MENU_ITEMS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "menu_items.json"

def get_customers_paths() -> Path:
    configured_path = os.getenv("CUSTOMER_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "customers.json"

def get_restaurant_managers_path() -> Path:
    configured_path = os.getenv("RESTAURANT_MANAGERS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "restaurant_managers.json"

def get_orders_path() -> Path:
    configured_path = os.getenv("ORDERS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "orders.json"


def get_users_path() -> Path:
    configured_path = os.getenv("USERS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "users.json"

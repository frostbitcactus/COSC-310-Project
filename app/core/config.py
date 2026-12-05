import os
import secrets
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
_GENERATED_AUTH_SECRET_KEY = secrets.token_urlsafe(32)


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

def get_users_path() -> Path:
    configured_path = os.getenv("USERS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "users.json"

def get_auth_secret_key() -> str:
    return os.getenv("AUTH_SECRET_KEY") or _GENERATED_AUTH_SECRET_KEY

def get_access_token_minutes() -> int:
    return int(os.getenv("AUTH_TOKEN_MINUTES", "60"))

def get_cart_path() -> Path:
    configured_path = os.getenv("CART_DATA_PATH") or os.getenv("CARTS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "carts.json"

def get_carts_path() -> Path:
    return get_cart_path()

def get_orders_path() -> Path:
    configured_path = os.getenv("ORDERS_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "orders.json"

def get_delivery_path() -> Path:
    configured_path = os.getenv("DELIVERY_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "delivery.json"

def get_driver_path() -> Path:
    configured_path = os.getenv("DRIVER_DATA_PATH")
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return PROJECT_ROOT / "data" / "drivers.json"

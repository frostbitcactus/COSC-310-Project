
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import pytest
from app.repositories.cart_repository import CartRepository
from app.schemas.cart import CartStored, CartStoredLine




def test_create_and_read_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")
    created = repo.get_or_create_active("customer-1@example.com")
    loaded = repo.get_active("customer-1@example.com")
    assert loaded is not None
    assert loaded.id == created.id
    assert loaded.customer_email == "customer-1@example.com"


def test_update_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")
    cart = repo.get_or_create_active("customer-1@example.com")
    cart.restaurant_id = "rest-001"
    cart.items.append(CartStoredLine(menu_item_id="menu-001", quantity=2))
    repo.save(cart)
    loaded = repo.get_active("customer-1@example.com")
    assert loaded is not None
    assert loaded.restaurant_id == "rest-001"
    assert loaded.items[0].menu_item_id == "menu-001"
    assert loaded.items[0].quantity == 2


def test_customer_only_has_one_active_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")
    first = repo.get_or_create_active("customer-1@example.com")
    second = repo.get_or_create_active("customer-1@example.com")
    assert first.id == second.id


def test_different_customers_get_different_carts(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")
    first = repo.get_or_create_active("customer-1@example.com")
    second = repo.get_or_create_active("customer-2@example.com")
    assert first.id != second.id


def test_cart_survives_repository_reopen(tmp_path):
    path = tmp_path / "carts.json"
    first_repo = CartRepository(path)
    cart = first_repo.get_or_create_active("customer-1@example.com")
    cart.restaurant_id = "rest-001"
    cart.items.append(CartStoredLine(menu_item_id="menu-001", quantity=3))
    first_repo.save(cart)
    second_repo = CartRepository(path)
    reopened = second_repo.get_active("customer-1@example.com")
    assert reopened is not None
    assert reopened.id == cart.id
    assert reopened.customer_email == "customer-1@example.com"
    assert reopened.restaurant_id == "rest-001"
    assert reopened.items[0].menu_item_id == "menu-001"
    assert reopened.items[0].quantity == 3


def test_concurrent_get_or_create_returns_one_cart(tmp_path):
    path = tmp_path / "carts.json"

    def get_cart():
        return CartRepository(path).get_or_create_active("customer-1@example.com")

    with ThreadPoolExecutor(max_workers=8) as executor:
        carts = list(executor.map(lambda _: get_cart(), range(8)))

    assert len({cart.id for cart in carts}) == 1
    assert CartRepository(path).get_active("customer-1@example.com").id == carts[0].id


def test_failed_write_preserves_existing_file(tmp_path):
    path = tmp_path / "carts.json"
    repo = CartRepository(path)
    cart = repo.get_or_create_active("customer-1@example.com")
    original = path.read_text(encoding="utf-8")
    cart.restaurant_id = "rest-001"
    with patch("app.repositories.cart_repository.os.replace") as replace:
        replace.side_effect = OSError("write failed")
        with pytest.raises(OSError, match="write failed"):
            repo.save(cart)
    assert path.read_text(encoding="utf-8") == original


def test_close_preserves_lines_and_allows_new_active_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")
    cart = repo.get_or_create_active("customer@example.com")
    cart.restaurant_id = "restaurant-1"
    cart.items.append(CartStoredLine(menu_item_id="item-1", quantity=2))
    repo.save(cart)
    closed = repo.close_active(cart.id)
    reopened = CartRepository(repo.path)
    assert closed.status == "closed"
    assert closed.items == cart.items
    assert reopened.get_active(cart.customer_email) is None
    assert reopened.get_or_create_active(cart.customer_email).id != cart.id
    with pytest.raises(ValueError, match="Active cart not found"):
        reopened.close_active(cart.id)



def test_rejects_second_active_cart_on_save(tmp_path):
    path = tmp_path / "carts.json"
    repo = CartRepository(path)
    original = repo.get_or_create_active("customer-1@example.com")
    saved_data = path.read_text(encoding="utf-8")
    second = CartStored(id="cart-second", customer_email="customer-1@example.com")

    with pytest.raises(ValueError, match="already has an active cart"):
        repo.save(second)

    assert path.read_text(encoding="utf-8") == saved_data
    reopened = CartRepository(path)
    saved = reopened.get_active("customer-1@example.com")
    assert saved is not None
    assert saved.id == original.id

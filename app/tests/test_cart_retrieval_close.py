import json
import pytest
from app.repositories.cart_repository import CartRepository
from app.schemas.cart import CartStored, CartStoredLine
from app.services.cart_service import CartService


def test_get_active_cart_returns_customer_cart(tmp_path):
    repository = CartRepository(tmp_path / "carts.json")
    cart = repository.get_or_create_active("customer@example.com")
    result = CartService(repository).get_active_cart("customer@example.com")
    assert result is not None
    assert result.id == cart.id
    assert result.customer_email == "customer@example.com"


def test_get_active_cart_returns_none_when_customer_has_no_cart(tmp_path):
    service = CartService(CartRepository(tmp_path / "carts.json"))
    assert service.get_active_cart("customer@example.com") is None


def test_close_cart_persists_closed_status(tmp_path):
    path = tmp_path / "carts.json"
    repository = CartRepository(path)
    cart = repository.get_or_create_active("customer@example.com")
    cart.restaurant_id = "rest-69dccb8159c94eb"
    cart.items.append(CartStoredLine(menu_item_id="menu-8bad2fa32f89415", quantity=2))
    repository.save(cart)
    closed = CartService(repository).close_cart(cart.id)
    reopened = json.loads(path.read_text(encoding="utf-8"))[0]
    assert closed.status == "closed"
    assert reopened["status"] == "closed"
    assert reopened["items"][0]["quantity"] == 2
    assert repository.get_active("customer@example.com") is None


def test_close_unknown_cart_reports_error(tmp_path):
    service = CartService(CartRepository(tmp_path / "carts.json"))
    with pytest.raises(ValueError, match="Active cart not found"):
        service.close_cart("cart-missing")


def test_get_active_cart_returns_restaurant_and_items(tmp_path):
    repository = CartRepository(tmp_path / "carts.json")
    cart = repository.get_or_create_active("customer@example.com")
    cart.restaurant_id = "rest-001"
    cart.items.append(CartStoredLine(menu_item_id="menu-001", quantity=2))
    repository.save(cart)
    result = CartService(repository).get_active_cart("customer@example.com")
    assert result is not None
    assert result.restaurant_id == "rest-001"
    assert result.items[0].menu_item_id == "menu-001"
    assert result.items[0].quantity == 2


def test_closed_cart_stays_closed_after_reopening_repository(tmp_path):
    path = tmp_path / "carts.json"
    repository = CartRepository(path)
    cart = repository.get_or_create_active("customer@example.com")
    CartService(repository).close_cart(cart.id)
    reopened = CartRepository(path)
    assert CartService(reopened).get_active_cart("customer@example.com") is None

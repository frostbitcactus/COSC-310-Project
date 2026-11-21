import pytest
from app.repositories.cart_repository import CartRepository
from app.services.cart_service import CartRuleError, CartService


class FakeCustomerReader:

    def __init__(self, active=True):
        self.active = active

    def is_active(self, customer_email):
        return self.active


class FakeItemReader:

    def __init__(self, orderable=True):
        self.orderable = orderable

    def get_orderable_item(self, restaurant_id, menu_item_id):
        if not self.orderable:
            return None
        return {"restaurant_id": restaurant_id, "menu_item_id": menu_item_id}


def make_service(tmp_path, active_customer=True, orderable_item=True):
    repo = CartRepository(tmp_path / "carts.json")
    service = CartService(repo, FakeCustomerReader(active_customer), FakeItemReader(orderable_item))
    return (service, repo)


def test_add_item_to_cart(tmp_path):
    service, _ = make_service(tmp_path)
    cart = service.add_item("customer-1@example.com", "rest-001", "menu-001", 2)
    assert cart.restaurant_id == "rest-001"
    assert len(cart.items) == 1
    assert cart.items[0].menu_item_id == "menu-001"
    assert cart.items[0].quantity == 2


def test_duplicate_add_increases_quantity(tmp_path):
    service, _ = make_service(tmp_path)
    service.add_item("customer-1@example.com", "rest-001", "menu-001", 2)
    cart = service.add_item("customer-1@example.com", "rest-001", "menu-001", 3)
    assert len(cart.items) == 1
    assert cart.items[0].quantity == 5


def test_mixed_restaurants_are_rejected(tmp_path):
    service, repo = make_service(tmp_path)
    service.add_item("customer-1@example.com", "rest-001", "menu-001", 1)
    with pytest.raises(CartRuleError):
        service.add_item("customer-1@example.com", "rest-002", "menu-002", 1)
    cart = repo.get_active("customer-1@example.com")
    assert cart.restaurant_id == "rest-001"
    assert len(cart.items) == 1
    assert cart.items[0].menu_item_id == "menu-001"


@pytest.mark.parametrize("quantity", [0, -1, 51, 1.5, True])
def test_invalid_quantities_are_rejected(tmp_path, quantity):
    service, repo = make_service(tmp_path)
    with pytest.raises(CartRuleError):
        service.add_item("customer-1@example.com", "rest-001", "menu-001", quantity)
    assert repo.get_active("customer-1@example.com") is None


def test_duplicate_add_over_max_is_rejected(tmp_path):
    service, repo = make_service(tmp_path)
    service.add_item("customer-1@example.com", "rest-001", "menu-001", 50)
    with pytest.raises(CartRuleError):
        service.add_item("customer-1@example.com", "rest-001", "menu-001", 1)
    cart = repo.get_active("customer-1@example.com")
    assert cart.items[0].quantity == 50


def test_invalid_item_is_rejected(tmp_path):
    service, repo = make_service(tmp_path, orderable_item=False)
    with pytest.raises(CartRuleError):
        service.add_item("customer-1@example.com", "rest-001", "menu-001", 1)
    assert repo.get_active("customer-1@example.com") is None


def test_inactive_customer_is_rejected(tmp_path):
    service, repo = make_service(tmp_path, active_customer=False)
    with pytest.raises(CartRuleError):
        service.add_item("customer-1@example.com", "rest-001", "menu-001", 1)
    assert repo.get_active("customer-1@example.com") is None


def test_concurrent_adds_preserve_all_quantities(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from types import SimpleNamespace

    path = tmp_path / "carts.json"
    customer_reader = SimpleNamespace(is_active=lambda email: True)
    item_reader = SimpleNamespace(get_orderable_item=lambda restaurant, item: object())

    def add(_):
        service = CartService(CartRepository(path), customer_reader, item_reader)
        return service.add_item("customer@example.com", "rest-1", "menu-1", 1)

    with ThreadPoolExecutor(max_workers=8) as executor:
        list(executor.map(add, range(20)))
    cart = CartRepository(path).get_active("customer@example.com")
    assert len(cart.items) == 1
    assert cart.items[0].quantity == 20


def test_added_item_persists_after_reopening_storage(tmp_path):
    service, repo = make_service(tmp_path)
    added = service.add_item("customer@example.com", "rest-001", "menu-001", 2)
    reopened = CartRepository(tmp_path / "carts.json")
    saved = reopened.get_active("customer@example.com")
    assert saved is not None
    assert saved.id == added.id
    assert saved.restaurant_id == "rest-001"
    assert saved.items[0].menu_item_id == "menu-001"
    assert saved.items[0].quantity == 2


def test_mixed_restaurant_rejection_preserves_saved_file(tmp_path):
    service, repo = make_service(tmp_path)
    service.add_item("customer@example.com", "rest-001", "menu-001", 2)
    path = tmp_path / "carts.json"
    original = path.read_text(encoding="utf-8")
    with pytest.raises(CartRuleError, match="another restaurant"):
        service.add_item("customer@example.com", "rest-002", "menu-002", 1)
    assert path.read_text(encoding="utf-8") == original
    saved = CartRepository(path).get_active("customer@example.com")
    assert saved is not None
    assert saved.restaurant_id == "rest-001"
    assert saved.items[0].quantity == 2

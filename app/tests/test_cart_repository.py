from app.repositories.cart_repository import CartRepository
from app.schemas.cart import CartStoredLine


def test_create_and_read_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")

    created = repo.get_or_create_active("customer-1")
    loaded = repo.get_active("customer-1")

    assert loaded is not None
    assert loaded.id == created.id
    assert loaded.customer_id == "customer-1"


def test_update_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")

    cart = repo.get_or_create_active("customer-1")
    cart.restaurant_id = "rest-001"

    cart.items.append(
        CartStoredLine(
            menu_item_id="menu-001",
            quantity=2
        )
    )

    repo.save(cart)

    loaded = repo.get_active("customer-1")

    assert loaded is not None
    assert loaded.restaurant_id == "rest-001"
    assert loaded.items[0].menu_item_id == "menu-001"
    assert loaded.items[0].quantity == 2


def test_customer_only_has_one_active_cart(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")

    first = repo.get_or_create_active("customer-1")
    second = repo.get_or_create_active("customer-1")

    assert first.id == second.id


def test_different_customers_get_different_carts(tmp_path):
    repo = CartRepository(tmp_path / "carts.json")

    first = repo.get_or_create_active("customer-1")
    second = repo.get_or_create_active("customer-2")

    assert first.id != second.id


def test_cart_survives_repository_reopen(tmp_path):
    path = tmp_path / "carts.json"

    first_repo = CartRepository(path)
    cart = first_repo.get_or_create_active("customer-1")

    cart.restaurant_id = "rest-001"
    cart.items.append(
        CartStoredLine(
            menu_item_id="menu-001",
            quantity=3
        )
    )

    first_repo.save(cart)

    second_repo = CartRepository(path)
    reopened = second_repo.get_active("customer-1")

    assert reopened is not None
    assert reopened.id == cart.id
    assert reopened.customer_id == "customer-1"
    assert reopened.restaurant_id == "rest-001"
    assert reopened.items[0].menu_item_id == "menu-001"
    assert reopened.items[0].quantity == 3
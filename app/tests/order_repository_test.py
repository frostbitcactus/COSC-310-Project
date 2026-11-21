import pytest

from app.repositories.order_repository import OrderRepository


def test_load_orders_returns_empty_list_when_file_is_missing(tmp_path):
    repository = OrderRepository(tmp_path / "orders.json")

    assert repository.load_orders() == []


def test_save_orders_persists_order_after_reopening(tmp_path):
    path = tmp_path / "orders.json"
    order = {
        "order_id": "order-0123456789abcde",
        "customer_id": "customer-1",
        "restaurant_id": "rest-0123456789abcde",
        "creation_time": "2026-11-09T18:00:00Z",
        "total_price": 24.0,
        "order_status": "placed",
        "items": [
            {
                "item_id": "menu-0123456789abcde",
                "name": "Cheese Pizza",
                "quantity": 2,
                "unit_price": 12.0,
            }
        ],
    }

    OrderRepository(path).save_orders([order])

    assert OrderRepository(path).load_orders() == [order]


def test_save_orders_preserves_existing_orders(tmp_path):
    repository = OrderRepository(tmp_path / "orders.json")
    first_order = {"order_id": "order-0123456789abcde"}
    second_order = {"order_id": "order-abcdef012345678"}

    repository.save_orders([first_order])
    repository.save_orders([second_order])

    assert repository.load_orders() == [first_order, second_order]


def test_get_by_id_returns_matching_order(tmp_path):
    repository = OrderRepository(tmp_path / "orders.json")
    first_order = {"order_id": "order-0123456789abcde"}
    second_order = {"order_id": "order-abcdef012345678"}
    repository.save_orders([first_order, second_order])

    assert repository.get_by_id(second_order["order_id"]) == second_order


def test_get_by_id_returns_none_for_unknown_order(tmp_path):
    repository = OrderRepository(tmp_path / "orders.json")
    repository.save_orders([{"order_id": "order-0123456789abcde"}])

    assert repository.get_by_id("order-abcdef012345678") is None


def test_save_orders_rejects_duplicate_id_without_changing_file(tmp_path):
    path = tmp_path / "orders.json"
    repository = OrderRepository(path)
    order = {"order_id": "order-0123456789abcde", "total_price": 24.0}
    repository.save_orders([order])
    original_contents = path.read_text(encoding="utf-8")
    new_order = {"order_id": "order-abcdef012345678"}
    duplicate_order = {"order_id": order["order_id"], "total_price": 48.0}

    with pytest.raises(ValueError, match="Order already exists"):
        repository.save_orders([new_order, duplicate_order])

    assert path.read_text(encoding="utf-8") == original_contents


def test_failed_serialization_preserves_existing_file(tmp_path):
    path = tmp_path / "orders.json"
    repository = OrderRepository(path)
    repository.save_orders([{"order_id": "first"}])
    before = path.read_bytes()

    with pytest.raises(TypeError):
        repository.save_orders([{"order_id": "second", "invalid": object()}])

    assert path.read_bytes() == before
    assert len(list(tmp_path.iterdir())) == 1


def test_concurrent_saves_preserve_every_order(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    path = tmp_path / "orders.json"

    def save(number):
        OrderRepository(path).save_orders([{"order_id": str(number)}])

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(save, range(12)))

    assert {order["order_id"] for order in OrderRepository(path).load_orders()} == {str(n) for n in range(12)}

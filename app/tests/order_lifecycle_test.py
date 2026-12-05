import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import pytest

from app.repositories.order_repository import OrderRepository
from app.schemas.order import Order
from app.schemas.users import UserReading, StoredUser
from app.services.order_service import (
    OrderService, InvalidOrderTransition, OrderPermissionDenied, OrderPersistenceFailed,
)
from app.services.order_status import can_transition
from app.tests.order_flow_fixtures import order_flow

REST = "rest-0123456789abcde"
OTHER_REST = "rest-fffffffffffffff"


def actor(role="restaurant_manager", restaurant_id=REST, email="manager@example.com"):
    return UserReading(email=email, full_name="Test User", phone_number="250-555-0123",
                       address="1 Main Street", active=True, role=role,
                       restaurant_id=restaurant_id if role == "restaurant_manager" else None)


@pytest.fixture
def lifecycle(tmp_path):
    repository = OrderRepository(tmp_path / "orders.json")
    order = Order(order_id="order-0123456789abcde", customer_id="customer@example.com",
                  restaurant_id=REST, creation_time=datetime.now(timezone.utc), total_price=12,
                  items=[dict(item_id="menu-0123456789abcde", name="Wrap", quantity=1, unit_price=10)],
                  delivery_address="Original address", restaurant_name="Original name",
                  subtotal=10, tax=1.2, delivery_fee=.8)
    record = order.model_dump(mode="json")
    record.update(cart_id="cart-0123456789abcde")
    repository.save_orders([record])
    return OrderService(repository), order, repository


# Explicit policy table, including every pair of lifecycle states for each actor.
STATUSES = ["placed", "accepted", "confirmed", "preparing", "ready_for_pickup",
            "out_for_delivery", "delivered", "cancelled"]
MANAGER_PUBLIC = {("placed", "accepted"), ("accepted", "preparing"),
                  ("confirmed", "preparing"), ("preparing", "ready_for_pickup"),
                  ("placed", "cancelled"), ("accepted", "cancelled"), ("confirmed", "cancelled")}
DELIVERY_PAIRS = {("ready_for_pickup", "out_for_delivery"), ("out_for_delivery", "delivered")}


@pytest.mark.parametrize("current", STATUSES)
@pytest.mark.parametrize("new", STATUSES)
@pytest.mark.parametrize("role", ["customer", "restaurant_manager", "admin"])
def test_public_transition_matrix(current, new, role):
    expected = (current, new) in (MANAGER_PUBLIC if role != "customer" else {("placed", "cancelled")})
    assert can_transition(current, new, role) is expected


@pytest.mark.parametrize("current", STATUSES)
@pytest.mark.parametrize("new", STATUSES)
@pytest.mark.parametrize("role", ["customer", "restaurant_manager", "admin"])
def test_delivery_transition_matrix(current, new, role):
    assert can_transition(current, new, role, delivery=True) is (
        role != "customer" and (current, new) in DELIVERY_PAIRS
    )


def test_status_update_preserves_all_purchase_and_internal_fields(lifecycle):
    service, order, repo = lifecycle
    before = repo.get_by_id(order.order_id)
    updated = service.transition(order.order_id, "accepted", actor())
    after = OrderRepository(repo.orders_path).get_by_id(order.order_id)
    assert updated.order_status == "accepted"
    assert updated.status_updated_at.tzinfo is not None
    assert {k:v for k,v in before.items() if k not in {"order_status", "status_updated_at"}} == {
        k:v for k,v in after.items() if k not in {"order_status", "status_updated_at"}}


@pytest.mark.parametrize("who", [actor(restaurant_id=OTHER_REST), actor("customer", email="other@example.com"),
                                 actor().model_copy(update={"active":False})])
def test_unauthorized_update_preserves_file(lifecycle, who):
    service, order, repo = lifecycle
    before = repo.orders_path.read_bytes()
    with pytest.raises(OrderPermissionDenied):
        service.transition(order.order_id, "accepted", who)
    assert repo.orders_path.read_bytes() == before


def test_own_customer_cancellation_and_terminal_state(lifecycle):
    service, order, repo = lifecycle
    customer = actor("customer", email=order.customer_id)
    assert service.cancel(order.order_id, customer).order_status == "cancelled"
    before = repo.orders_path.read_bytes()
    with pytest.raises(InvalidOrderTransition): service.cancel(order.order_id, customer)
    with pytest.raises(InvalidOrderTransition): service.transition(order.order_id, "accepted", actor())
    assert repo.orders_path.read_bytes() == before


def test_customer_cannot_cancel_after_acceptance_but_manager_can(lifecycle):
    service, order, repo = lifecycle
    service.transition(order.order_id, "accepted", actor())
    with pytest.raises(InvalidOrderTransition):
        service.cancel(order.order_id, actor("customer", email=order.customer_id))
    assert service.cancel(order.order_id, actor()).order_status == "cancelled"


def test_legacy_confirmed_orders_load_and_advance(lifecycle):
    service, order, repo = lifecycle
    repo.replace_order({"order_id":order.order_id, "order_status":"confirmed"})
    assert service.transition(order.order_id, "preparing", actor()).order_status == "preparing"


def test_failed_status_write_preserves_original_file(lifecycle, monkeypatch):
    service, order, repo = lifecycle
    before = repo.orders_path.read_bytes()
    def fail(*args, **kwargs): raise OSError("Disk full")
    monkeypatch.setattr(repo, "_write_orders", fail)
    with pytest.raises(OrderPersistenceFailed): service.transition(order.order_id, "accepted", actor())
    assert repo.orders_path.read_bytes() == before


def test_invalid_replacement_serialization_preserves_original_file(lifecycle):
    service, order, repo = lifecycle
    before = repo.orders_path.read_bytes()
    with pytest.raises(TypeError): repo.replace_order({"order_id":order.order_id,"invalid":object()})
    assert repo.orders_path.read_bytes() == before


def test_concurrent_transitions_do_not_both_advance_from_placed(lifecycle):
    service, order, repo = lifecycle
    def attempt():
        try: service.transition(order.order_id, "accepted", actor()); return "saved"
        except InvalidOrderTransition: return "rejected"
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _:attempt(), range(2))) == ["rejected", "saved"]


def test_only_delivery_adapter_can_perform_delivery_steps_and_compensate(lifecycle):
    service, order, repo = lifecycle
    manager = actor()
    for status in ["accepted", "preparing", "ready_for_pickup"]:
        service.transition(order.order_id, status, manager)
    before = service.get_by_id(order.order_id)
    with pytest.raises(InvalidOrderTransition): service.transition(order.order_id,"out_for_delivery",manager)
    delivery = service.for_delivery()
    after = delivery.transition(order.order_id,"out_for_delivery",manager)
    assert after.order_status == "out_for_delivery"
    assert delivery.restore_after_failure(before, after, manager) == before
    assert service.get_by_id(order.order_id) == before


def test_compensation_cannot_overwrite_a_later_transition(lifecycle):
    service, order, repo = lifecycle
    for status in ["accepted", "preparing", "ready_for_pickup"]:
        service.transition(order.order_id,status,actor())
    delivery = service.for_delivery()
    before = service.get_by_id(order.order_id)
    picked_up = delivery.transition(order.order_id,"out_for_delivery",actor())
    delivery.transition(order.order_id,"delivered",actor())
    with pytest.raises(InvalidOrderTransition): delivery.restore_after_failure(before,picked_up,actor())
    assert service.get_by_id(order.order_id).order_status == "delivered"


def test_filters_and_unknown_replacement_do_not_create_orders(lifecycle):
    service, order, repo = lifecycle
    assert service.list_for_customer(actor("customer", email=order.customer_id)) == [order]
    assert service.list_for_customer(actor("customer", email="other@example.com")) == []
    assert service.list_for_restaurant(REST,actor()) == [order]
    assert service.list_all(actor("admin")) == [order]
    with pytest.raises(OrderPermissionDenied): service.list_all(actor())
    assert repo.replace_order({"order_id":"order-fffffffffffffff"}) is None
    assert len(repo.load_orders()) == 1


def login_headers_for(f, role, restaurant_id=None, email=None):
    from app.routes.auth_router import get_auth_service
    user = StoredUser(email=email or f"{role}@example.com", full_name="M3 Actor", phone_number="250-555-0123",
                      address="2 Main Street", active=True, role=role, restaurant_id=restaurant_id,
                      password_hash="unused-test-password-hash")
    f["users"].create_user(user)
    return {"Authorization":"Bearer "+get_auth_service().create_access_token(user)}


def test_real_checkout_manager_progress_customer_cancellation_and_reloaded_snapshot(order_flow):
    f = order_flow
    created = f["client"].post("/checkout",headers=f["headers"])
    assert created.status_code == 201
    order = created.json(); endpoint=f"/orders/{order['order_id']}"
    manager = login_headers_for(f,"restaurant_manager",order["restaurant_id"])
    assert f["client"].get(f"/restaurants/{order['restaurant_id']}/orders",headers=manager).json()[0]["order_id"] == order["order_id"]
    for status in ["accepted","preparing","ready_for_pickup"]:
        response=f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":status})
        assert response.status_code == 200,response.text
    # A public request cannot bypass delivery assignment by selecting its target state.
    assert f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":"delivered"}).status_code == 409
    assert f["client"].post(endpoint+"/cancel",headers=f["headers"]).status_code == 409
    saved = OrderRepository(f["paths"]["orders"]).get_by_id(order["order_id"])
    assert saved["items"] == order["items"] and saved["total_price"] == order["total_price"]
    assert saved["order_status"] == "ready_for_pickup"


def test_cancel_eligible_order_and_reject_skipped_or_terminal_state(order_flow):
    f=order_flow
    order=f["client"].post("/checkout",headers=f["headers"]).json()
    endpoint=f"/orders/{order['order_id']}"
    manager=login_headers_for(f,"restaurant_manager",order["restaurant_id"])
    before=f["paths"]["orders"].read_bytes()
    assert f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":"preparing"}).status_code == 409
    assert f["paths"]["orders"].read_bytes() == before
    assert f["client"].post(endpoint+"/cancel",headers=f["headers"]).json()["order_status"] == "cancelled"
    assert f["client"].post(endpoint+"/cancel",headers=f["headers"]).status_code == 409
    assert f["client"].get(endpoint,headers=f["headers"]).json()["items"] == order["items"]


def test_order_lifecycle_auth_matrix_and_documentation(order_flow):
    f=order_flow
    order=f["client"].post("/checkout",headers=f["headers"]).json(); endpoint=f"/orders/{order['order_id']}"
    manager=login_headers_for(f,"restaurant_manager",order["restaurant_id"])
    other=login_headers_for(f,"restaurant_manager",OTHER_REST,email="other-manager@example.com")
    admin=login_headers_for(f,"admin")
    assert f["client"].patch(endpoint+"/status",json={"order_status":"accepted"}).status_code == 401
    assert f["client"].patch(endpoint+"/status",headers=f["headers"],json={"order_status":"accepted"}).status_code == 403
    assert f["client"].patch(endpoint+"/status",headers=other,json={"order_status":"accepted"}).status_code == 403
    assert f["client"].get(endpoint,headers=other).status_code == 403
    assert f["client"].get("/admin/orders",headers=manager).status_code == 403
    assert f["client"].get("/admin/orders",headers=admin).status_code == 200
    assert f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":"unknown"}).status_code == 422
    assert f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":"accepted","delivery":True}).status_code == 422
    f["users"].deactivate_user("restaurant_manager@example.com")
    assert f["client"].patch(endpoint+"/status",headers=manager,json={"order_status":"accepted"}).status_code == 401
    schema=f["client"].get("/openapi.json").json()
    assert "409" in schema["paths"]["/orders/{order_id}/status"]["patch"]["responses"]


def test_api_persistence_failure_returns_503_and_keeps_order(order_flow,monkeypatch):
    f=order_flow; order=f["client"].post("/checkout",headers=f["headers"]).json()
    manager=login_headers_for(f,"restaurant_manager",order["restaurant_id"])
    before=f["paths"]["orders"].read_bytes()
    def fail(*args,**kwargs):raise OSError("Disk full")
    monkeypatch.setattr(OrderRepository,"replace_order",fail)
    response=f["client"].patch(f"/orders/{order['order_id']}/status",headers=manager,json={"order_status":"accepted"})
    assert response.status_code == 503
    assert f["paths"]["orders"].read_bytes() == before


def test_delivered_order_stays_readable_and_rejects_api_cancellation(order_flow):
    f = order_flow
    order = f["client"].post("/checkout", headers=f["headers"]).json()
    manager = actor(restaurant_id=order["restaurant_id"])
    service = OrderService(OrderRepository(f["paths"]["orders"]))
    for status in ["accepted", "preparing", "ready_for_pickup"]:
        service.transition(order["order_id"], status, manager)
    # Exercise the terminal API rule independently of unmerged delivery routes.
    delivery_orders = service.for_delivery()
    delivery_orders.transition(order["order_id"], "out_for_delivery", manager)
    delivery_orders.transition(order["order_id"], "delivered", manager)
    manager_headers = login_headers_for(f, "restaurant_manager", order["restaurant_id"])
    before = f["paths"]["orders"].read_bytes()
    endpoint = f"/orders/{order['order_id']}"
    for headers in [f["headers"], manager_headers]:
        response = f["client"].post(endpoint + "/cancel", headers=headers)
        assert response.status_code == 409
        saved = f["client"].get(endpoint, headers=headers)
        assert saved.status_code == 200
        assert saved.json()["order_status"] == "delivered"
        assert saved.json()["items"] == order["items"]
    assert f["paths"]["orders"].read_bytes() == before

import json
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.exception_handlers import register_exception_handlers
from app.core.config import get_auth_secret_key, get_users_path
from app.main import app
from app.repositories.user_repository import UserRepository
from app.routes.auth_router import (
    get_active_customer, get_current_admin, get_current_restaurant_manager, get_current_user,
    require_roles,
)
from app.schemas.users import UserReading
from app.services.auth_service import AuthService
from app.tests.conftest import USER_RECORDS
from app.tests.order_flow_fixtures import order_flow

CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
MANAGER_EMAIL = "noah.lindqvist.yeg@gmail.com"
ADMIN_EMAIL = "pakd.admin@example.com"

client = TestClient(app)


@pytest.fixture
def protected_client(users_path):
    test_app = FastAPI()
    register_exception_handlers(test_app)

    @test_app.get("/any")
    def any_user(user: UserReading = Depends(get_current_user)):
        return {"email": user.email}

    @test_app.get("/customer")
    def customer_only(user: UserReading = Depends(get_active_customer)):
        return {"email": user.email}

    @test_app.get("/manager")
    def manager_only(user: UserReading = Depends(get_current_restaurant_manager)):
        return {"restaurant_id": user.restaurant_id}

    @test_app.get("/admin")
    def admin_only(user: UserReading = Depends(get_current_admin)):
        return {"email": user.email}

    @test_app.get("/manager-or-admin")
    def manager_or_admin(user: UserReading = Depends(require_roles("restaurant_manager", "admin"))):
        return {"email": user.email, "role": user.role}

    return TestClient(test_app)


def _login(email, password):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_login_returns_bearer_token_and_safe_user(users_path):
    response = _login(CUSTOMER_EMAIL, "Cedar-Forest")

    body = response.json()
    assert response.status_code == 200
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    assert body["user"]["email"] == CUSTOMER_EMAIL
    assert body["user"]["role"] == "customer"
    assert "password" not in response.text


def test_login_email_is_case_insensitive(users_path):
    assert _login(CUSTOMER_EMAIL.upper(), "Cedar-Forest").status_code == 200


def test_wrong_password_and_unknown_email_return_the_same_401(users_path):
    wrong_password = _login(CUSTOMER_EMAIL, "wrong-password")
    unknown_email = _login("nobody@example.com", "Cedar-Forest")

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json() == {"detail": "Incorrect email or password"}


def test_deactivated_account_cannot_log_in(users_path):
    response = _login("chloe.macleod.yyc@gmail.com", "Prairie-Chinook")

    assert response.status_code == 403
    assert response.json() == {"detail": "Account is deactivated"}


@pytest.mark.parametrize("body", [
    {"email": "not-an-email", "password": "Cedar-Forest"},
    {"email": CUSTOMER_EMAIL},
    {"email": CUSTOMER_EMAIL, "password": ""},
    {"email": CUSTOMER_EMAIL, "password": "Cedar-Forest", "role": "admin"},
])
def test_invalid_login_input_returns_422(users_path, body):
    assert client.post("/auth/login", json=body).status_code == 422


def test_me_returns_the_signed_in_user(auth_headers):
    response = client.get("/auth/me", headers=auth_headers(MANAGER_EMAIL))

    assert response.status_code == 200
    assert response.json()["role"] == "restaurant_manager"
    assert response.json()["restaurant_id"] == "rest-69dccb8159c94eb"
    assert "password_hash" not in response.json()


@pytest.mark.parametrize("headers", [
    {},
    {"Authorization": "Bearer not-a-token"},
    {"Authorization": "Basic bGlhbTpDZWRhci1Gb3Jlc3Q="},
    {"Authorization": "Bearer"},
])
def test_missing_or_invalid_credentials_return_401(users_path, headers):
    response = client.get("/auth/me", headers=headers)

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_expired_token_returns_401(users_path):
    repository = UserRepository(get_users_path())
    customer = repository.get_by_email(CUSTOMER_EMAIL)
    assert customer is not None
    token = AuthService(repository, get_auth_secret_key(), -1).create_access_token(customer)

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Token has expired"}


def test_account_deactivated_after_login_is_rejected_on_the_next_request(auth_headers, users_path):
    headers = auth_headers(CUSTOMER_EMAIL)
    assert client.get("/auth/me", headers=headers).status_code == 200

    UserRepository(users_path).deactivate_user(CUSTOMER_EMAIL)

    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Account is deactivated"}


@pytest.mark.parametrize("email, path, status", [
    (CUSTOMER_EMAIL, "/any", 200),
    (CUSTOMER_EMAIL, "/customer", 200),
    (CUSTOMER_EMAIL, "/manager", 403),
    (CUSTOMER_EMAIL, "/admin", 403),
    (MANAGER_EMAIL, "/manager", 200),
    (MANAGER_EMAIL, "/customer", 403),
    (ADMIN_EMAIL, "/admin", 200),
    (ADMIN_EMAIL, "/customer", 403),
])
def test_role_dependencies_allow_only_their_role(protected_client, auth_headers, email, path, status):
    assert protected_client.get(path, headers=auth_headers(email)).status_code == status


@pytest.mark.parametrize("path", ["/any", "/customer", "/manager", "/admin"])
def test_role_dependencies_reject_signed_out_requests(protected_client, path):
    assert protected_client.get(path).status_code == 401


def test_sign_in_as_helper_replaces_real_credentials(sign_in_as, fake_user):
    user = sign_in_as(fake_user("restaurant_manager"))

    response = client.get("/auth/me")

    assert response.status_code == 200
    assert response.json() == user.model_dump()


def test_fake_user_can_sign_in_with_any_role(fake_user):
    assert fake_user().role == "customer"
    assert fake_user("admin", active=False).active is False
    assert fake_user("restaurant_manager").restaurant_id == "rest-69dccb8159c94eb"


NEW_CUSTOMER = {
    "email": "ava.singh@example.com",
    "full_name": "Ava Singh",
    "phone_number": "250-555-0177",
    "address": "88 Bernard Ave, Kelowna, BC",
    "password": "Okanagan-Lake",
}


def test_register_creates_a_customer_that_is_saved_and_can_sign_in(users_path):
    response = client.post("/auth/register", json=NEW_CUSTOMER)

    body = response.json()
    assert response.status_code == 201
    assert (body["role"], body["active"], body["email"]) == ("customer", True, "ava.singh@example.com")
    assert "password" not in response.text
    stored = UserRepository(users_path).get_by_email("ava.singh@example.com")
    assert stored is not None
    assert stored.full_name == "Ava Singh"
    assert _login(NEW_CUSTOMER["email"], NEW_CUSTOMER["password"]).json()["user"] == body


def test_register_rejects_duplicate_email_with_409_and_no_new_record(users_path, user_records):
    response = client.post("/auth/register", json={**NEW_CUSTOMER, "email": CUSTOMER_EMAIL.upper()})

    assert response.status_code == 409
    assert response.json() == {"detail": "Email is already registered"}
    assert len(UserRepository(users_path).get_all()) == len(user_records)


@pytest.mark.parametrize("change", [
    {"email": "not-an-email"},
    {"phone_number": "12345"},
    {"password": "short"},
    {"full_name": " "},
    {"role": "admin"},
    {"id": "user-aaaaaaaaaaaaaaa"},
])
def test_register_rejects_invalid_input_with_422_and_no_new_record(users_path, user_records, change):
    response = client.post("/auth/register", json={**NEW_CUSTOMER, **change})

    assert response.status_code == 422
    assert len(UserRepository(users_path).get_all()) == len(user_records)


def test_deactivation_blocks_a_protected_operation_for_a_registered_customer(users_path):
    registered = client.post("/auth/register", json=NEW_CUSTOMER).json()
    headers = {"Authorization": f"Bearer {_login(NEW_CUSTOMER['email'], NEW_CUSTOMER['password']).json()['access_token']}"}
    assert client.get("/auth/me", headers=headers).json() == registered

    UserRepository(get_users_path()).deactivate_user(registered["email"])

    assert client.get("/auth/me", headers=headers).status_code == 401
    assert _login(NEW_CUSTOMER["email"], NEW_CUSTOMER["password"]).status_code == 403
    stored = UserRepository(users_path).get_by_email(registered["email"])
    assert stored is not None
    assert stored.active is False


@pytest.mark.parametrize("path", ["/cart", "/customers/me"])
def test_shared_authentication_handler_preserves_errors_across_routers(users_path, path):
    before = users_path.read_bytes()
    response = client.get(path)
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
    assert response.headers["www-authenticate"] == "Bearer"
    assert users_path.read_bytes() == before


def test_registration_storage_failure_is_not_reported_as_invalid_input(users_path, monkeypatch):
    before = users_path.read_bytes()

    def fail(self, users):
        raise OSError("Storage unavailable")

    monkeypatch.setattr(UserRepository, "_save_users", fail)
    response = TestClient(app, raise_server_exceptions=False).post("/auth/register", json=NEW_CUSTOMER)
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert users_path.read_bytes() == before


def test_corrupt_user_storage_is_not_reported_as_bad_credentials(users_path):
    users_path.write_text("not-json", encoding="utf-8")
    before = users_path.read_bytes()
    credentials = {"email": CUSTOMER_EMAIL, "password": "Cedar-Forest"}
    response = TestClient(app, raise_server_exceptions=False).post("/auth/login", json=credentials)
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert users_path.read_bytes() == before


@pytest.mark.parametrize("email, role", [(MANAGER_EMAIL, "restaurant_manager"), (ADMIN_EMAIL, "admin")])
def test_multiple_allowed_roles_use_real_authentication(protected_client, auth_headers, email, role):
    response = protected_client.get("/manager-or-admin", headers=auth_headers(email))
    assert response.status_code == 200
    assert response.json() == {"email": email, "role": role}


def test_multiple_roles_reject_customer_without_changing_users(protected_client, auth_headers, users_path):
    before = users_path.read_bytes()
    response = protected_client.get("/manager-or-admin", headers=auth_headers(CUSTOMER_EMAIL))
    assert response.status_code == 403
    assert response.json() == {"detail": "Your role does not allow this action"}
    assert users_path.read_bytes() == before


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer invalid"}, {"Authorization": "Basic invalid"}])
def test_multiple_roles_reject_missing_or_invalid_credentials(protected_client, headers):
    response = protected_client.get("/manager-or-admin", headers=headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_multiple_roles_reject_expired_token(protected_client, users_path):
    repo = UserRepository(users_path)
    token = AuthService(repo, get_auth_secret_key(), -1).create_access_token(repo.get_by_email(MANAGER_EMAIL))
    response = protected_client.get("/manager-or-admin", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Token has expired"}


def test_multiple_roles_reload_account_state(protected_client, auth_headers, users_path):
    headers = auth_headers(MANAGER_EMAIL)
    UserRepository(users_path).deactivate_user(MANAGER_EMAIL)
    before = users_path.read_bytes()
    response = protected_client.get("/manager-or-admin", headers=headers)
    assert response.status_code == 401
    assert response.json() == {"detail": "Account is deactivated"}
    assert users_path.read_bytes() == before


@pytest.mark.parametrize("roles", [(), ("driver",), ("",), ("customer", "driver")])
def test_multiple_role_configuration_rejects_missing_or_unknown_roles(roles):
    with pytest.raises(ValueError, match="At least one valid user role"):
        require_roles(*roles)


def test_multiple_roles_support_current_user_override(protected_client, fake_user):
    manager = fake_user("restaurant_manager")
    protected_client.app.dependency_overrides[get_current_user] = lambda: manager
    try:
        response = protected_client.get("/manager-or-admin")
        assert response.status_code == 200
        assert response.json()["email"] == manager.email
    finally:
        protected_client.app.dependency_overrides.pop(get_current_user, None)


@pytest.mark.parametrize("path, email, detail", [
    ("/customer", MANAGER_EMAIL, "Only customers can perform this action"),
    ("/manager", CUSTOMER_EMAIL, "Only restaurant managers can perform this action"),
    ("/admin", CUSTOMER_EMAIL, "Only admins can perform this action"),
])
def test_existing_role_dependencies_keep_forbidden_messages(protected_client, auth_headers, path, email, detail):
    response = protected_client.get(path, headers=auth_headers(email))
    assert response.status_code == 403
    assert response.json() == {"detail": detail}


@pytest.fixture
def m3_access(order_flow, monkeypatch):
    f = order_flow
    records = [dict(record) for record in USER_RECORDS]
    other_manager = dict(next(record for record in records if record["email"] == MANAGER_EMAIL))
    other_manager.update(email="other.manager@example.com", restaurant_id="rest-12512ce6e8ed402")
    records.append(other_manager)
    f["paths"]["users"].write_text(json.dumps(json.loads(f["paths"]["users"].read_text()) + records))
    for name, records in [("deliveries", []), ("drivers", [{"id": "driver-123456789abcdef", "name": "Test Driver"}])]:
        f["paths"][name] = f["paths"]["orders"].parent / (name + ".json")
        f["paths"][name].write_text(json.dumps(records))
        monkeypatch.setenv("DELIVERY_DATA_PATH" if name == "deliveries" else "DRIVER_DATA_PATH", str(f["paths"][name]))
    f["tokens"] = {"owner": f["headers"]}
    f["emails"] = {"owner": f["email"], "customer": CUSTOMER_EMAIL, "manager": MANAGER_EMAIL,
                   "other_manager": other_manager["email"], "admin": ADMIN_EMAIL}
    for role, password in [("customer", "Cedar-Forest"), ("manager", "Maple-Harbour"),
                           ("other_manager", "Maple-Harbour"), ("admin", "Summit-Admin")]:
        response = f["client"].post("/auth/login", json={"email": f["emails"][role], "password": password})
        assert response.status_code == 200, response.text
        f["tokens"][role] = {"Authorization": "Bearer " + response.json()["access_token"]}
    response = f["client"].post("/checkout", headers=f["tokens"]["owner"])
    assert response.status_code == 201, response.text
    f["order_id"] = response.json()["order_id"]
    for status in ["accepted", "preparing", "ready_for_pickup"]:
        response = f["client"].patch(f"/orders/{f['order_id']}/status", headers=f["tokens"]["manager"], json={"order_status": status})
        assert response.status_code == 200, response.text
    response = f["client"].post(f"/orders/{f['order_id']}/delivery", headers=f["tokens"]["manager"])
    assert response.status_code == 201, response.text
    f["delivery_id"] = response.json()["id"]
    staff = {"manager", "admin"}
    owners = staff | {"owner"}
    f["read_access"] = [
        ("/orders", {"owner", "customer"}),
        (f"/orders/{f['order_id']}", owners),
        (f"/restaurants/{f['cart'].restaurant_id}/orders", staff),
        ("/admin/orders", {"admin"}),
        ("/deliveries", staff | {"other_manager"}),
        (f"/deliveries/{f['delivery_id']}", owners),
        (f"/orders/{f['order_id']}/delivery", owners),
        (f"/deliveries/{f['delivery_id']}/customer", staff),
        ("/drivers", staff | {"other_manager"}),
        ("/reports/revenue-by-restaurant", {"admin"}),
        ("/reports/top-menu-items", {"admin"}),
        ("/reports/order-counts", {"admin"}),
    ]
    f["mutations"] = [
        ("PATCH", f"/orders/{f['order_id']}/status", {"order_status": "preparing"}),
        ("POST", f"/orders/{f['order_id']}/cancel", None),
        ("POST", f"/orders/{f['order_id']}/delivery", None),
        ("PATCH", f"/deliveries/{f['delivery_id']}/assign/driver-123456789abcdef", None),
        ("PATCH", f"/deliveries/{f['delivery_id']}/pickup", None),
        ("PATCH", f"/deliveries/{f['delivery_id']}/complete", None),
    ]
    f["requests"] = [("GET", path, None) for path, roles in f["read_access"]] + f["mutations"]
    return f


def _m3_stored_files(f):
    return {name: path.read_bytes() for name, path in f["paths"].items()}


@pytest.mark.parametrize("role", ["owner", "customer", "manager", "other_manager", "admin"])
def test_m3_read_permissions_and_ownership(m3_access, role):
    f = m3_access
    before = _m3_stored_files(f)
    for path, allowed in f["read_access"]:
        response = f["client"].get(path, headers=f["tokens"][role])
        assert response.status_code == (200 if role in allowed else 403), (role, path, response.text)
        if (path == "/orders" and role == "customer") or (path == "/deliveries" and role == "other_manager"):
            assert response.json() == []
    assert _m3_stored_files(f) == before


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer invalid"}, {"Authorization": "Basic invalid"}])
def test_m3_rejected_credentials_preserve_storage(m3_access, headers):
    f = m3_access
    before = _m3_stored_files(f)
    for method, path, body in f["requests"]:
        response = f["client"].request(method, path, headers=headers, json=body)
        assert response.status_code == 401, (method, path, response.text)
    assert _m3_stored_files(f) == before


def test_m3_expired_token_preserves_storage(m3_access):
    f = m3_access
    user = f["users"].get_by_email(f["email"])
    assert user is not None
    token = AuthService(f["users"], get_auth_secret_key(), -1).create_access_token(user)
    before = _m3_stored_files(f)
    for method, path, body in f["requests"]:
        response = f["client"].request(method, path, headers={"Authorization": "Bearer " + token}, json=body)
        assert response.status_code == 401, (method, path, response.text)
    assert _m3_stored_files(f) == before


@pytest.mark.parametrize("role", ["owner", "manager", "admin"])
def test_m3_deactivated_accounts_preserve_storage(m3_access, role):
    f = m3_access
    f["users"].deactivate_user(f["emails"][role])
    before = _m3_stored_files(f)
    for method, path, body in f["requests"]:
        response = f["client"].request(method, path, headers=f["tokens"][role], json=body)
        assert response.status_code == 401, (role, method, path, response.text)
    assert _m3_stored_files(f) == before


@pytest.mark.parametrize("role", ["owner", "customer", "other_manager"])
def test_m3_rejected_mutations_preserve_storage(m3_access, role):
    f = m3_access
    before = _m3_stored_files(f)
    for method, path, body in f["mutations"]:
        response = f["client"].request(method, path, headers=f["tokens"][role], json=body)
        expected = 409 if role == "owner" and path.endswith("/cancel") else 403
        assert response.status_code == expected, (role, method, path, response.text)
        assert _m3_stored_files(f) == before


@pytest.mark.parametrize("role", ["manager", "admin"])
def test_m3_allowed_staff_delivery_workflow(m3_access, role):
    f = m3_access
    response = f["client"].post("/cart/items", headers=f["tokens"]["owner"], json={
        "restaurant_id": f["cart"].restaurant_id, "menu_item_id": f["cart"].items[0].menu_item_id, "quantity": 2,
    })
    assert response.status_code == 201, response.text
    order = f["client"].post("/checkout", headers=f["tokens"]["owner"])
    assert order.status_code == 201, order.text
    order_id = order.json()["order_id"]
    for status in ["accepted", "preparing", "ready_for_pickup"]:
        response = f["client"].patch(f"/orders/{order_id}/status", headers=f["tokens"][role], json={"order_status": status})
        assert response.status_code == 200, response.text
    drivers = f["client"].get("/drivers", headers=f["tokens"][role])
    assert drivers.status_code == 200, drivers.text
    response = f["client"].post(f"/orders/{order_id}/delivery", headers=f["tokens"][role])
    assert response.status_code == 201, response.text
    delivery_id = response.json()["id"]
    for action in ["assign/" + drivers.json()[0]["id"], "pickup", "complete"]:
        response = f["client"].patch(f"/deliveries/{delivery_id}/{action}", headers=f["tokens"][role])
        assert response.status_code == 200, response.text
    saved = f["client"].get(f"/orders/{order_id}", headers=f["tokens"]["owner"])
    assert saved.status_code == 200
    assert saved.json()["order_status"] == "delivered"


def test_delivery_address_stays_at_checkout_after_profile_change(m3_access):
    f = m3_access
    order = f["client"].get(f"/orders/{f['order_id']}", headers=f["tokens"]["owner"]).json()
    saved_address = order["delivery_address"]
    changed_address = "99 New Street, Kelowna, BC"
    assert saved_address != changed_address
    response = f["client"].patch("/customers/me", headers=f["tokens"]["owner"], json={"address": changed_address})
    assert response.status_code == 200, response.text
    assert response.json()["address"] == changed_address
    before = _m3_stored_files(f)
    for role in ["manager", "admin"]:
        response = f["client"].get(f"/deliveries/{f['delivery_id']}/customer", headers=f["tokens"][role])
        assert response.status_code == 200, response.text
        assert response.json()["address"] == saved_address
    assert _m3_stored_files(f) == before

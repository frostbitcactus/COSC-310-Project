import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.config import get_auth_secret_key, get_users_path
from app.main import app
from app.repositories.user_repository import UserRepository
from app.routes.auth_router import (
    get_active_customer, get_current_admin, get_current_restaurant_manager, get_current_user,
)
from app.schemas.users import UserReading
from app.services.auth_service import AuthService

CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
CUSTOMER_ID = "user-0c1a2b3c4d5e6f7"
MANAGER_EMAIL = "noah.lindqvist.yeg@gmail.com"
ADMIN_EMAIL = "pakd.admin@example.com"

client = TestClient(app)


@pytest.fixture
def protected_client(users_path):
    test_app = FastAPI()

    @test_app.get("/any")
    def any_user(user: UserReading = Depends(get_current_user)):
        return {"id": user.id}

    @test_app.get("/customer")
    def customer_only(user: UserReading = Depends(get_active_customer)):
        return {"id": user.id}

    @test_app.get("/manager")
    def manager_only(user: UserReading = Depends(get_current_restaurant_manager)):
        return {"restaurant_id": user.restaurant_id}

    @test_app.get("/admin")
    def admin_only(user: UserReading = Depends(get_current_admin)):
        return {"id": user.id}

    return TestClient(test_app)


def _login(email, password):
    return client.post("/auth/login", json={"email": email, "password": password})


def test_login_returns_bearer_token_and_safe_user(users_path):
    response = _login(CUSTOMER_EMAIL, "Cedar-Forest")

    body = response.json()
    assert response.status_code == 200
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 3600
    assert body["user"]["id"] == CUSTOMER_ID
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
    token = AuthService(repository, get_auth_secret_key(), -1).create_access_token(repository.get_by_id(CUSTOMER_ID))

    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Token has expired"}


def test_account_deactivated_after_login_is_rejected_on_the_next_request(auth_headers, users_path):
    headers = auth_headers(CUSTOMER_EMAIL)
    assert client.get("/auth/me", headers=headers).status_code == 200

    UserRepository(users_path).deactivate_user(CUSTOMER_ID)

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

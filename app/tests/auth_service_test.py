from datetime import datetime, timezone

import jwt
import pytest
from pydantic import ValidationError

from app.repositories.user_repository import UserRepository
from app.schemas.users import LoginRequest, UserRegistration
from app.services.auth_service import (
    TOKEN_ALGORITHM, AccountInactive, AuthenticationFailed, AuthService, EmailAlreadyRegistered,
    password_hasher,
)

SECRET = "test-secret-key-that-is-at-least-32-bytes"
CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
INACTIVE_EMAIL = "chloe.macleod.yyc@gmail.com"


@pytest.fixture
def repository(users_path):
    return UserRepository(users_path)


@pytest.fixture
def service(repository):
    return AuthService(repository, SECRET, token_minutes=30)


def _login(service, email="liam.vance.kelowna@gmail.com", password="Cedar-Forest"):
    return service.login(LoginRequest(email=email, password=password))


def test_stored_passwords_are_argon2_hashes_of_the_password(repository):
    stored = repository.get_by_email(CUSTOMER_EMAIL).password_hash

    assert stored.startswith("$argon2id$")
    assert stored != "Cedar-Forest"
    assert password_hasher.verify("Cedar-Forest", stored)


def test_login_returns_a_token_for_the_user_that_expires_after_the_configured_minutes(service):
    result = _login(service)

    claims = jwt.decode(result.access_token, SECRET, algorithms=[TOKEN_ALGORITHM])
    assert result.user.email == CUSTOMER_EMAIL == claims["sub"]
    assert result.token_type == "bearer"
    assert result.expires_in == 30 * 60
    assert claims["exp"] - claims["iat"] == 30 * 60
    assert set(claims) == {"sub", "iat", "exp"}


def test_login_result_never_contains_password_data(service):
    dumped = _login(service).model_dump_json()

    assert "password" not in dumped
    assert "argon2" not in dumped


@pytest.mark.parametrize("email, password", [
    ("liam.vance.kelowna@gmail.com", "wrong-password"),
    ("nobody@example.com", "Cedar-Forest"),
    ("chloe.macleod.yyc@gmail.com", "wrong-password"),
])
def test_wrong_password_or_unknown_email_fail_with_the_same_message(service, email, password):
    with pytest.raises(AuthenticationFailed, match="^Incorrect email or password$"):
        _login(service, email, password)


def test_inactive_account_with_correct_password_cannot_log_in(service):
    with pytest.raises(AccountInactive):
        _login(service, "chloe.macleod.yyc@gmail.com", "Prairie-Chinook")


def test_current_user_is_loaded_from_storage_without_the_password_hash(service):
    user = service.get_current_user(_login(service).access_token)

    assert user.email == CUSTOMER_EMAIL
    assert "password_hash" not in user.model_dump()


def test_current_user_reflects_the_stored_account_not_the_token(service, repository):
    token = _login(service).access_token
    repository.update_user(CUSTOMER_EMAIL, {"address": "2 New Rd, Kelowna, BC"})

    assert service.get_current_user(token).address == "2 New Rd, Kelowna, BC"


def test_token_is_rejected_after_the_account_is_deactivated(service, repository):
    token = _login(service).access_token
    repository.deactivate_user(CUSTOMER_EMAIL)

    with pytest.raises(AuthenticationFailed, match="deactivated"):
        service.get_current_user(token)


def test_expired_token_is_rejected(repository):
    expired_service = AuthService(repository, SECRET, token_minutes=-1)
    token = expired_service.create_access_token(repository.get_by_email(CUSTOMER_EMAIL))

    with pytest.raises(AuthenticationFailed, match="expired"):
        expired_service.get_current_user(token)


@pytest.mark.parametrize("token", [
    "not-a-token",
    jwt.encode({"sub": CUSTOMER_EMAIL, "exp": datetime(2999, 1, 1, tzinfo=timezone.utc)},
               "another-secret-key-that-is-at-least-32-bytes", algorithm=TOKEN_ALGORITHM),
    jwt.encode({"sub": CUSTOMER_EMAIL}, SECRET, algorithm=TOKEN_ALGORITHM),
    jwt.encode({"exp": datetime(2999, 1, 1, tzinfo=timezone.utc)}, SECRET, algorithm=TOKEN_ALGORITHM),
])
def test_tampered_or_incomplete_tokens_are_rejected(service, token):
    with pytest.raises(AuthenticationFailed, match="Invalid token"):
        service.get_current_user(token)


def test_token_for_a_user_that_no_longer_exists_is_rejected(service, repository, users_path, write_json, user_records):
    token = _login(service).access_token
    write_json(users_path, user_records[1:])

    with pytest.raises(AuthenticationFailed, match="no longer exists"):
        service.get_current_user(token)


def _registration(**overrides) -> UserRegistration:
    fields = {
        "email": "Ava.Singh@Example.com",
        "full_name": "  Ava Singh ",
        "phone_number": "250-555-0177",
        "address": "88 Bernard Ave, Kelowna, BC",
        "password": "Okanagan-Lake",
    }
    return UserRegistration(**{**fields, **overrides})


def test_registration_creates_an_active_customer_with_a_hashed_password(service, repository):
    created = service.register_customer(_registration())

    stored = UserRepository(repository.path).get_by_email(created.email)
    assert stored is not None
    assert created.email == "ava.singh@example.com"
    assert created.full_name == "Ava Singh"
    assert (created.role, created.active, created.restaurant_id) == ("customer", True, None)
    assert stored.password_hash.startswith("$argon2id$")
    assert "Okanagan-Lake" not in stored.password_hash
    assert password_hasher.verify("Okanagan-Lake", stored.password_hash)
    assert "password_hash" not in created.model_dump()


def test_registered_customer_can_log_in(service):
    created = service.register_customer(_registration())

    assert _login(service, "ava.singh@example.com", "Okanagan-Lake").user == created


def test_a_deactivated_customers_email_cannot_be_registered_again(service, users_path):
    before = users_path.read_text()

    with pytest.raises(EmailAlreadyRegistered):
        service.register_customer(_registration(email=INACTIVE_EMAIL))

    assert users_path.read_text() == before


def test_duplicate_registration_is_rejected_without_writing(service, users_path):
    before = users_path.read_text()

    with pytest.raises(EmailAlreadyRegistered):
        service.register_customer(_registration(email="LIAM.vance.kelowna@gmail.com"))

    assert users_path.read_text() == before


@pytest.mark.parametrize("change", [
    {"email": "not-an-email"},
    {"full_name": "   "},
    {"address": ""},
    {"phone_number": "2505550177"},
    {"password": "short"},
    {"password": "x" * 129},
    {"role": "admin"},
    {"active": False},
    {"id": "user-aaaaaaaaaaaaaaa"},
    {"password_hash": "$argon2id$fake"},
])
def test_registration_input_rejects_invalid_or_protected_fields(change):
    with pytest.raises(ValidationError):
        _registration(**change)

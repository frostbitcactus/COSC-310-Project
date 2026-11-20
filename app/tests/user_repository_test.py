import json

import pytest
from pydantic import ValidationError

from app.core.config import PROJECT_ROOT, get_users_path
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserEmailTaken, UserRepository
from app.schemas.users import StoredUser

CUSTOMER_EMAIL = "liam.vance.kelowna@gmail.com"
MANAGER_EMAIL = "noah.lindqvist.yeg@gmail.com"
UNKNOWN_EMAIL = "nobody@example.com"


def _new_user(**overrides) -> StoredUser:
    fields = {
        "email": "new.customer@example.com",
        "full_name": "New Customer",
        "phone_number": "250-555-0199",
        "address": "1 Main St, Kelowna, BC",
        "password_hash": "$argon2id$v=19$m=65536,t=3,p=4$c2FsdA$aGFzaA",
        "active": True,
        "role": "customer",
    }
    return StoredUser(**{**fields, **overrides})


def _stored_records(path) -> list[dict]:
    with open(path) as file:
        return json.load(file)


def test_get_all_reads_every_stored_user(users_path, user_records):
    users = UserRepository(users_path).get_all()

    assert [user.email for user in users] == [record["email"] for record in user_records]
    assert {user.role for user in users} == {"customer", "restaurant_manager", "admin"}


def test_missing_file_reads_as_no_users(tmp_path):
    repository = UserRepository(tmp_path / "missing.json")

    assert repository.get_all() == []
    assert repository.get_by_email(CUSTOMER_EMAIL) is None


def test_get_by_email_returns_user_and_none_for_unknown(users_path):
    repository = UserRepository(users_path)

    assert repository.get_by_email(MANAGER_EMAIL).restaurant_id == "rest-69dccb8159c94eb"
    assert repository.get_by_email(UNKNOWN_EMAIL) is None


def test_get_by_email_ignores_case_and_spaces(users_path):
    repository = UserRepository(users_path)

    assert repository.get_by_email("  Liam.Vance.Kelowna@GMAIL.com ").email == CUSTOMER_EMAIL


def test_created_user_is_read_back_by_a_new_repository_with_the_same_email(users_path, user_records):
    created = UserRepository(users_path).create_user(_new_user())

    reopened = UserRepository(users_path)
    assert reopened.get_by_email(created.email) == created
    assert len(reopened.get_all()) == len(user_records) + 1
    assert [user.email for user in reopened.get_all()][:len(user_records)] == [r["email"] for r in user_records]


def test_create_user_writes_a_new_file_when_none_exists(tmp_path):
    path = tmp_path / "users.json"

    UserRepository(path).create_user(_new_user())

    assert [record["email"] for record in _stored_records(path)] == ["new.customer@example.com"]


def test_duplicate_email_is_rejected_without_writing(users_path):
    before = users_path.read_text()

    with pytest.raises(UserEmailTaken):
        UserRepository(users_path).create_user(_new_user(email="LIAM.VANCE.KELOWNA@gmail.com"))

    assert users_path.read_text() == before


def test_update_user_saves_changes_and_preserves_other_fields_and_users(users_path, user_records):
    updated = UserRepository(users_path).update_user(CUSTOMER_EMAIL, {"address": "2 New Rd, Kelowna, BC"})

    records = _stored_records(users_path)
    assert updated.address == "2 New Rd, Kelowna, BC"
    assert records[0] == {**user_records[0], "address": "2 New Rd, Kelowna, BC"}
    assert records[1:] == user_records[1:]


def test_update_user_finds_users_by_email_ignoring_case(users_path):
    updated = UserRepository(users_path).update_user(" LIAM.Vance.Kelowna@gmail.com", {"full_name": "Liam V"})

    assert updated.email == CUSTOMER_EMAIL
    assert UserRepository(users_path).get_by_email(CUSTOMER_EMAIL).full_name == "Liam V"


def test_update_user_rejects_email_changes_and_unknown_users(users_path):
    before = users_path.read_text()
    repository = UserRepository(users_path)

    with pytest.raises(ValueError):
        repository.update_user(CUSTOMER_EMAIL, {"email": "liam.new@example.com"})
    with pytest.raises(ValueError):
        repository.update_user(CUSTOMER_EMAIL, {"email": CUSTOMER_EMAIL})
    assert repository.update_user(UNKNOWN_EMAIL, {"address": "Nowhere"}) is None
    assert users_path.read_text() == before


def test_update_user_rejects_invalid_values_without_writing(users_path):
    before = users_path.read_text()
    repository = UserRepository(users_path)

    with pytest.raises(ValidationError):
        repository.update_user(CUSTOMER_EMAIL, {"phone_number": "12345"})
    with pytest.raises(ValidationError):
        repository.update_user(CUSTOMER_EMAIL, {"role": "driver"})

    assert users_path.read_text() == before


def test_deactivate_user_persists_inactive_state(users_path):
    UserRepository(users_path).deactivate_user(CUSTOMER_EMAIL)

    assert UserRepository(users_path).get_by_email(CUSTOMER_EMAIL).active is False
    assert UserRepository(users_path).deactivate_user(UNKNOWN_EMAIL) is None


def test_reading_view_never_contains_the_password_hash(users_path):
    user = UserRepository(users_path).get_by_email(CUSTOMER_EMAIL)

    assert "password_hash" not in user.to_reading().model_dump()


@pytest.mark.parametrize("change", [
    {"role": "driver"},
    {"email": "not-an-email"},
    {"password_hash": ""},
    {"restaurant_id": "rest-69dccb8159c94eb"},
])
def test_invalid_stored_records_are_rejected_when_read(users_path, user_records, write_json, change):
    write_json(users_path, [{**user_records[0], **change}])

    with pytest.raises(ValidationError):
        UserRepository(users_path).get_all()


@pytest.mark.parametrize("records", [
    {"not": "a list"},
    "duplicate emails",
])
def test_inconsistent_user_files_are_rejected(users_path, user_records, write_json, records):
    if records == "duplicate emails":
        records = [user_records[0], {**user_records[3], "email": user_records[0]["email"].upper()}]
    write_json(users_path, records)

    with pytest.raises(ValueError):
        UserRepository(users_path).get_all()


def test_users_path_is_configurable(monkeypatch, tmp_path):
    monkeypatch.setenv("USERS_DATA_PATH", str(tmp_path / "custom.json"))
    assert get_users_path() == (tmp_path / "custom.json").resolve()

    monkeypatch.delenv("USERS_DATA_PATH")
    assert get_users_path() == PROJECT_ROOT / "data" / "users.json"


def test_committed_users_are_valid_and_linked_to_existing_restaurants():
    users = UserRepository(PROJECT_ROOT / "data" / "users.json").get_all()
    restaurant_ids = {restaurant.id for restaurant in RestaurantRepository(PROJECT_ROOT / "data" / "restaurants.json").get_all()}

    assert {user.role for user in users} == {"customer", "restaurant_manager", "admin"}
    assert all(user.password_hash.startswith("$argon2id$") for user in users)
    managed = [user.restaurant_id for user in users if user.restaurant_id is not None]
    assert set(managed) <= restaurant_ids
    assert len(managed) == len(set(managed))

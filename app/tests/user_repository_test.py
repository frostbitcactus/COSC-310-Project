import json

import pytest
from pydantic import ValidationError

from app.core.config import PROJECT_ROOT, get_users_path
from app.repositories.restaurant_repository import RestaurantRepository
from app.repositories.user_repository import UserEmailTaken, UserRepository
from app.schemas.users import StoredUser

CUSTOMER_ID = "user-0c1a2b3c4d5e6f7"
MANAGER_ID = "user-2e3f4a5b6c7d8e9"


def _new_user(**overrides) -> StoredUser:
    fields = {
        "id": "user-aaaaaaaaaaaaaaa",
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

    assert [user.id for user in users] == [record["id"] for record in user_records]
    assert {user.role for user in users} == {"customer", "restaurant_manager", "admin"}


def test_missing_file_reads_as_no_users(tmp_path):
    repository = UserRepository(tmp_path / "missing.json")

    assert repository.get_all() == []
    assert repository.get_by_id(CUSTOMER_ID) is None


def test_get_by_id_returns_user_and_none_for_unknown(users_path):
    repository = UserRepository(users_path)

    assert repository.get_by_id(MANAGER_ID).restaurant_id == "rest-69dccb8159c94eb"
    assert repository.get_by_id("user-fffffffffffffff") is None


def test_get_by_email_ignores_case_and_spaces(users_path):
    repository = UserRepository(users_path)

    assert repository.get_by_email("  Liam.Vance.Kelowna@GMAIL.com ").id == CUSTOMER_ID
    assert repository.get_by_email("nobody@example.com") is None


def test_created_user_is_read_back_by_a_new_repository_with_the_same_id(users_path, user_records):
    created = UserRepository(users_path).create_user(_new_user())

    reopened = UserRepository(users_path)
    assert reopened.get_by_id(created.id) == created
    assert len(reopened.get_all()) == len(user_records) + 1
    assert [user.id for user in reopened.get_all()][:len(user_records)] == [r["id"] for r in user_records]


def test_create_user_writes_a_new_file_when_none_exists(tmp_path):
    path = tmp_path / "users.json"

    UserRepository(path).create_user(_new_user())

    assert [record["id"] for record in _stored_records(path)] == ["user-aaaaaaaaaaaaaaa"]


def test_duplicate_email_is_rejected_without_writing(users_path):
    before = users_path.read_text()

    with pytest.raises(UserEmailTaken):
        UserRepository(users_path).create_user(_new_user(email="LIAM.VANCE.KELOWNA@gmail.com"))

    assert users_path.read_text() == before


def test_duplicate_id_is_rejected_without_writing(users_path):
    before = users_path.read_text()

    with pytest.raises(ValueError):
        UserRepository(users_path).create_user(_new_user(id=CUSTOMER_ID))

    assert users_path.read_text() == before


def test_update_user_saves_changes_and_preserves_other_fields_and_users(users_path, user_records):
    updated = UserRepository(users_path).update_user(CUSTOMER_ID, {"address": "2 New Rd, Kelowna, BC"})

    records = _stored_records(users_path)
    assert updated.address == "2 New Rd, Kelowna, BC"
    assert records[0] == {**user_records[0], "address": "2 New Rd, Kelowna, BC"}
    assert records[1:] == user_records[1:]


def test_update_user_rejects_id_changes_and_unknown_users(users_path):
    repository = UserRepository(users_path)

    with pytest.raises(ValueError):
        repository.update_user(CUSTOMER_ID, {"id": "user-bbbbbbbbbbbbbbb"})
    assert repository.update_user("user-fffffffffffffff", {"address": "Nowhere"}) is None


def test_update_user_rejects_invalid_values_and_taken_emails_without_writing(users_path):
    before = users_path.read_text()
    repository = UserRepository(users_path)

    with pytest.raises(ValidationError):
        repository.update_user(CUSTOMER_ID, {"phone_number": "12345"})
    with pytest.raises(UserEmailTaken):
        repository.update_user(CUSTOMER_ID, {"email": "pakd.admin@example.com"})

    assert users_path.read_text() == before


def test_deactivate_user_persists_inactive_state(users_path):
    UserRepository(users_path).deactivate_user(CUSTOMER_ID)

    assert UserRepository(users_path).get_by_id(CUSTOMER_ID).active is False
    assert UserRepository(users_path).deactivate_user("user-fffffffffffffff") is None


def test_reading_view_never_contains_the_password_hash(users_path):
    user = UserRepository(users_path).get_by_id(CUSTOMER_ID)

    assert "password_hash" not in user.to_reading().model_dump()


@pytest.mark.parametrize("change", [
    {"id": "customer-1"},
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
    "duplicate ids",
    "duplicate emails",
])
def test_inconsistent_user_files_are_rejected(users_path, user_records, write_json, records):
    if records == "duplicate ids":
        records = [user_records[0], {**user_records[2], "id": user_records[0]["id"]}]
    elif records == "duplicate emails":
        records = [user_records[0], {**user_records[3], "email": user_records[0]["email"]}]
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

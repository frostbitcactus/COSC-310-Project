import json, pytest

from pydantic import ValidationError
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerReading, CustomerUpdating

def test_get_customer(customers_path):
    repository = CustomerRepository(customers_path)

    customer : CustomerReading | None = repository.get_customer("liam.vance.kelowna@gmail.com")

    assert customer is not None
    assert customer.full_name == "Liam Vance"
    assert customer.phone_number == "250-555-0148"

def test_get_customer_case_insensitive(customers_path):
    repository = CustomerRepository(customers_path)

    customer : CustomerReading | None = repository.get_customer("LIAM.VANCE.KELOWNA@GMAIL.COM")

    assert customer is not None
    assert customer.full_name == "Liam Vance"

def test_get_customer_unknown_customer(customers_path):
    repository = CustomerRepository(customers_path)

    customer : CustomerReading | None = repository.get_customer("unknown@gmail.com")

    assert customer is None

def test_update_customer(customers_path):
    repository = CustomerRepository(customers_path)

    data = CustomerUpdating(full_name="Liam Smith")
    customer : CustomerReading | None = repository.update_customer("liam.vance.kelowna@gmail.com", data)

    assert customer is not None
    assert customer.full_name == "Liam Smith"

def test_update_customer_partial_update_preserves_fields(customers_path):
    repository = CustomerRepository(customers_path)

    data = CustomerUpdating(full_name="Liam Smith")

    repository.update_customer("liam.vance.kelowna@gmail.com", data)

    with open(customers_path, "r") as file:
        customer_records = json.load(file)

    customer = customer_records[0]

    assert customer["full_name"] == "Liam Smith"
    assert customer["phone_number"] == "250-555-0148"
    assert customer["address"] == "1420 Lakeshore Rd, Kelowna, BC V1W 3G4"
    assert customer["active"] is True
    assert customer["role"] == "customer"
    assert customer["password_hash"] != ""

def test_update_customer_with_invalid_phone_number(customers_path):
    repository = CustomerRepository(customers_path)

    with pytest.raises(ValidationError):
        data = CustomerUpdating(phone_number="123")
        repository.update_customer("liam.vance.kelowna@gmail.com", data)


import pytest
from app.repositories.customer_repository import CustomerRepository
from app.services.customer_service import CustomerService, CustomerNotFound
from app.schemas.customer import CustomerUpdating

@pytest.fixture
def service(customers_path) -> CustomerService:
    return CustomerService(CustomerRepository(customers_path))

def test_get_customer(service):
    customer = service.get_customer("liam.vance.kelowna@gmail.com")
    assert customer.full_name == "Liam Vance"

def test_get_customer_unknown_customer(service):
    with pytest.raises(CustomerNotFound):
        service.get_customer("unknown@gmail.com")

def test_update_customer_partial_update(service):
    data = CustomerUpdating(full_name="Liam Smith")

    customer = service.update_customer("liam.vance.kelowna@gmail.com", data)

    assert customer.full_name == "Liam Smith"
    assert customer.phone_number == "250-555-0148"
    assert customer.address == "1420 Lakeshore Rd, Kelowna, BC V1W 3G4"

def test_update_customer_unknown_customer(service):
    data = CustomerUpdating(full_name="Unknown")

    with pytest.raises(CustomerNotFound):
        service.update_customer("unknown@gmail.com", data)

def test_deactivate_customer(service):
    customer = service.deactivate_customer("liam.vance.kelowna@gmail.com")

    assert customer.active is False 

def test_deactivate_unknown_customer(service):
    with pytest.raises(CustomerNotFound):
        service.deactivate_customer("unknown@gmail.com")
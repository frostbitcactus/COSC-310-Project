from app.schemas.customer import CustomerReading, CustomerUpdating
from app.repositories.customer_repository import CustomerRepository


class CustomerNotFound(Exception):
    pass

class CustomerInvalidFields(Exception):
    pass

class CustomerService:
    def __init__(self, customer_repository: CustomerRepository,):
          self.customer_repository = customer_repository

    def get_customer(self, email : str) -> CustomerReading | None: 
        customer : CustomerReading | None = self.customer_repository.get_customer(email)

        if customer is None:
            raise CustomerNotFound(email)
        
        return customer
    
    def update_customer(self, email : str, data : CustomerUpdating) -> CustomerReading | None:
        customer : CustomerReading | None = self.customer_repository.update_customer(email, data)

        if customer is None:
            raise CustomerNotFound(email)

        return customer

    def deactivate_customer(self, email : str) -> CustomerReading | None:
        customer : CustomerReading | None = self.customer_repository.deactivate_customer(email)

        if customer is None:
            raise CustomerNotFound(email)
        
        return customer


    

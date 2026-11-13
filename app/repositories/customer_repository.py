import json, os
from pathlib import Path
from app.schemas.customer import CustomerReading, CustomerUpdating, CustomerWriting

class CustomerRepository:
    def __init__(self, path) -> None:
        self.path = Path(path)

    def _get_customer_records(self) -> list[dict]:
        if self.path.exists():
            with open(self.path, "r") as file:
                return json.load(file)
        
        return []

    def get_customer(self, email : str) -> CustomerReading | None: 
        for customer in self._get_customer_records():
            if customer["email"].lower() == email.lower():
                return  CustomerReading(**customer)
            
        return None

    def update_customer(self, email : str, data : CustomerUpdating) -> CustomerReading | None:
        customers_records : list[dict] = self._get_customer_records()

        for index, customer in enumerate(customers_records):
            if customer["email"].lower() == email.lower():
                update_data : dict = data.model_dump(exclude_unset = True)

                for dictionary_keys, values in update_data.items():
                    customer[dictionary_keys] = values

                customers_records[index] = customer

                with open(self.path, "w") as file:
                    json.dump(customers_records, file, indent = 4)

                return CustomerReading(**customers_records[index])
            
        return None

    def deactivate_customer(self, email : str) -> CustomerReading | None:
        customers_records : list[dict] = self._get_customer_records()

        for index, customer in enumerate(customers_records):
            if customer["email"].lower() == email.lower():
                customer["active"] = False
                customers_records[index] = customer

                with open(self.path, "w") as file:
                    json.dump(customers_records, file, indent = 4)

                return CustomerReading(**customers_records[index])
            
        return None
import json
from pathlib import Path

class OrderRepository:

    def __init__(self, path):
        self.orders_path = path


    def load_orders(self) -> list[dict]: # handles the first time the file is loaded
        if not self.orders_path.exists():
            return []
        with self.orders_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save_orders(self, orders: list[dict]) -> None:
        model_orders = self.load_orders()
        for order in orders:
            if any(existing_order["order_id"] == order["order_id"] for existing_order in model_orders):
                raise ValueError("Order already exists")
            model_orders.append(order)
        with self.orders_path.open("w", encoding="utf-8") as f:
            json.dump(model_orders, f, indent=4)

    def get_by_id(self, order_id) -> dict | None:
        orders = self.load_orders()
        for order in orders:
            if order_id == order["order_id"]:
                return order
        return None
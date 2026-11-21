import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock


class OrderRepository:
    _write_lock = Lock()

    def __init__(self, path):
        self.orders_path = Path(path)

    def load_orders(self) -> list[dict]:
        if not self.orders_path.exists():
            return []
        with self.orders_path.open("r", encoding="utf-8") as file:
            orders = json.load(file)
        if not isinstance(orders, list):
            raise ValueError("Order data must be a JSON list")
        return orders

    def save_orders(self, orders: list[dict]) -> None:
        with self._write_lock:
            stored_orders = self.load_orders()
            for order in orders:
                if any(existing["order_id"] == order["order_id"] for existing in stored_orders):
                    raise ValueError("Order already exists")
                stored_orders.append(order)

            self.orders_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path = None
            try:
                with NamedTemporaryFile(
                    mode="w", encoding="utf-8", dir=self.orders_path.parent, delete=False,
                ) as file:
                    temporary_path = Path(file.name)
                    json.dump(stored_orders, file, indent=4, allow_nan=False)
                temporary_path.replace(self.orders_path)
            finally:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)

    def get_by_id(self, order_id: str) -> dict | None:
        for order in self.load_orders():
            if order_id == order["order_id"]:
                return order
        return None

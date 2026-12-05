import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock


class OrderRepository:
    # Reentrant so a service can hold this lock across load/check/replace.
    _write_lock = RLock()

    def __init__(self, path):
        self.orders_path = Path(path)

    def transaction(self):
        """Serialize a complete read/check/write operation in this process."""
        return self._write_lock

    def load_orders(self) -> list[dict]:
        with self._write_lock:
            if not self.orders_path.exists():
                return []
            with self.orders_path.open("r", encoding="utf-8") as file:
                orders = json.load(file)
            if not isinstance(orders, list):
                raise ValueError("Order data must be a JSON list")
            return orders

    def _write_orders(self, orders: list[dict]) -> None:
        self.orders_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.orders_path.parent, delete=False,
            ) as file:
                temporary_path = Path(file.name)
                json.dump(orders, file, indent=4, allow_nan=False)
            temporary_path.replace(self.orders_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def save_orders(self, orders: list[dict]) -> None:
        with self._write_lock:
            stored_orders = self.load_orders()
            for order in orders:
                if any(existing["order_id"] == order["order_id"] for existing in stored_orders):
                    raise ValueError("Order already exists")
                stored_orders.append(order)
            self._write_orders(stored_orders)

    def replace_order(self, order) -> dict | None:
        """Replace an existing record; keep internal and future snapshot fields."""
        changes = order.model_dump(mode="json") if hasattr(order, "model_dump") else dict(order)
        with self._write_lock:
            stored = self.load_orders()
            for index, existing in enumerate(stored):
                if existing["order_id"] == changes["order_id"]:
                    stored[index] = {**existing, **changes}
                    self._write_orders(stored)
                    return stored[index]
            return None

    def get_by_id(self, order_id: str) -> dict | None:
        return next((order for order in self.load_orders() if order_id == order["order_id"]), None)

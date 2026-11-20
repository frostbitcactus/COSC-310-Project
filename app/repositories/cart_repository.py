import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from uuid import uuid4
from app.schemas.cart import CartStored


class CartRepository:
    _lock = RLock()

    def __init__(self, path: Path):
        self.path = Path(path)

    def _read_all(self) -> list[CartStored]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [CartStored.model_validate(cart) for cart in data]

    def _write_all(self, carts: list[CartStored]) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp_path = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w",
                    encoding="utf-8",
                    dir=self.path.parent,
                    prefix=f".{self.path.name}.",
                    suffix=".tmp",
                    delete=False,
                ) as temp_file:
                    temp_path = Path(temp_file.name)
                    json.dump([cart.model_dump(mode="json") for cart in carts], temp_file, indent=2)
                    temp_file.flush()
                    os.fsync(temp_file.fileno())
                os.replace(temp_path, self.path)
            except Exception:
                if temp_path is not None:
                    temp_path.unlink(missing_ok=True)
                raise

    def get_active(self, customer_email: str) -> CartStored | None:
        with self._lock:
            for cart in self._read_all():
                if cart.customer_email == customer_email and cart.status == "active":
                    return cart
            return None

    def get_or_create_active(self, customer_email: str) -> CartStored:
        with self._lock:
            carts = self._read_all()
            for cart in carts:
                if cart.customer_email == customer_email and cart.status == "active":
                    return cart
            new_cart = CartStored(id=f"cart-{uuid4().hex[:15]}", customer_email=customer_email)
            carts.append(new_cart)
            self._write_all(carts)
            return new_cart

    def save(self, updated_cart: CartStored) -> CartStored:
        with self._lock:
            carts = self._read_all()
            if updated_cart.status == "active":
                for cart in carts:
                    same_customer = cart.customer_email == updated_cart.customer_email
                    different_cart = cart.id != updated_cart.id
                    active_cart = cart.status == "active"
                    if same_customer and different_cart and active_cart:
                        raise ValueError("Customer already has an active cart")
            for index, cart in enumerate(carts):
                if cart.id == updated_cart.id:
                    carts[index] = updated_cart
                    self._write_all(carts)
                    return updated_cart
            raise ValueError("Cart not found")

    def close_active(self, cart_id: str) -> CartStored:
        with self._lock:
            carts = self._read_all()
            for index, cart in enumerate(carts):
                if cart.id == cart_id and cart.status == "active":
                    cart.status = "closed"
                    carts[index] = cart
                    self._write_all(carts)
                    return cart
            raise ValueError("Active cart not found")

    def transaction(self):
        return self._lock

    def clear_active(self, customer_email: str) -> CartStored | None:
        with self._lock:
            carts = self._read_all()
            for index, cart in enumerate(carts):
                if cart.customer_email == customer_email and cart.status == "active":
                    cart.items.clear()
                    cart.restaurant_id = None
                    carts[index] = cart
                    self._write_all(carts)
                    return cart
            return None

import json
from pathlib import Path
from uuid import uuid4

from app.schemas.cart import CartStored


class CartRepository:
    def __init__(self, path: Path):
        self.path = Path(path)

    def _read_all(self) -> list[CartStored]:
        if not self.path.exists():
            return []

        data = json.loads(self.path.read_text(encoding="utf-8"))

        return [
            CartStored.model_validate(cart)
            for cart in data
        ]

    def _write_all(self, carts: list[CartStored]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)

        data = [
            cart.model_dump(mode="json")
            for cart in carts
        ]

        self.path.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )

    def get_active(self, customer_id: str) -> CartStored | None:
        carts = self._read_all()

        for cart in carts:
            if cart.customer_id == customer_id and cart.status == "active":
                return cart

        return None

    def get_or_create_active(self, customer_id: str) -> CartStored:
        carts = self._read_all()

        for cart in carts:
            if cart.customer_id == customer_id and cart.status == "active":
                return cart

        new_cart = CartStored(
            id=f"cart-{uuid4().hex[:15]}",
            customer_id=customer_id
        )

        carts.append(new_cart)
        self._write_all(carts)

        return new_cart

    def save(self, updated_cart: CartStored) -> CartStored:
        carts = self._read_all()

        if updated_cart.status == "active":
            for cart in carts:
                same_customer = cart.customer_id == updated_cart.customer_id
                different_cart = cart.id != updated_cart.id
                active_cart = cart.status == "active"

                if same_customer and different_cart and active_cart:
                    raise ValueError(
                        "Customer already has an active cart"
                    )

        for index, cart in enumerate(carts):
            if cart.id == updated_cart.id:
                carts[index] = updated_cart
                self._write_all(carts)
                return updated_cart

        raise ValueError("Cart not found")
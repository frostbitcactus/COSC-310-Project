from app.repositories.cart_repository import CartRepository
from app.schemas.cart import CartStored


class CartService:

    def __init__(self, repository: CartRepository):
        self.repository = repository

    def get_active_cart(self, customer_email: str) -> CartStored | None:
        return self.repository.get_active(customer_email)

    def close_cart(self, cart_id: str) -> CartStored:
        return self.repository.close_active(cart_id)

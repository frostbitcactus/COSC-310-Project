from app.repositories.cart_repository import CartRepository
from app.schemas.cart import CartStored, CartStoredLine


class CartRuleError(ValueError):
    pass



class CartService:

    def __init__(self, repository: CartRepository, customer_reader=None, item_reader=None):
        self.repository = repository
        self.customer_reader = customer_reader
        self.item_reader = item_reader

    def get_active_cart(self, customer_email: str) -> CartStored | None:
        return self.repository.get_active(customer_email)

    def close_cart(self, cart_id: str) -> CartStored:
        return self.repository.close_active(cart_id)

    def get_cart(self, customer_email: str) -> CartStored | None:
        self._validate_customer(customer_email)
        return self.repository.get_active(customer_email)

    def add_item(
        self, customer_email: str, restaurant_id: str, menu_item_id: str, quantity: int
    ) -> CartStored:
        self._validate_customer(customer_email)
        self._validate_quantity(quantity)
        self._validate_item(restaurant_id, menu_item_id)
        with self.repository.transaction():
            cart = self.repository.get_active(customer_email)
            if cart is not None and cart.restaurant_id not in (None, restaurant_id):
                raise CartRuleError("Cannot add items from another restaurant")
            if cart is None:
                cart = self.repository.get_or_create_active(customer_email)
            for line in cart.items:
                if line.menu_item_id == menu_item_id:
                    new_quantity = line.quantity + quantity
                    self._validate_quantity(new_quantity)
                    line.quantity = new_quantity
                    self.repository.save(cart)
                    return cart
            cart.restaurant_id = restaurant_id
            cart.items.append(CartStoredLine(menu_item_id=menu_item_id, quantity=quantity))
            self.repository.save(cart)
            return cart

    def _validate_customer(self, customer_email: str) -> None:
        if not self.customer_reader.is_active(customer_email):
            raise CartRuleError("Customer is inactive")

    def _validate_quantity(self, quantity: int) -> None:
        if type(quantity) is not int or not 1 <= quantity <= 50:
            raise CartRuleError("Quantity must be between 1 and 50")

    def _validate_item(self, restaurant_id: str, menu_item_id: str) -> None:
        if self.item_reader.get_orderable_item(restaurant_id, menu_item_id) is None:
            raise CartRuleError("Menu item is not orderable")

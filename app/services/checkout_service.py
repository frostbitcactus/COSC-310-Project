from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal

from app.schemas.menu_item import MenuItemReading
from app.schemas.order_item import OrderItem
from app.schemas.restaurant import RestaurantReading
from app.services.order_snapshot import CalculateTotals, snapshot_order


class InvalidCheckout(ValueError):
    pass


@dataclass(frozen=True)
class CheckoutCustomer:
    customer_id: str
    active: bool


@dataclass(frozen=True)
class CheckoutCart:
    cart_id: str
    customer_id: str
    restaurant_id: str
    quantities: dict[str, int]


@dataclass(frozen=True)
class ValidatedCheckout:
    cart_id: str
    customer_id: str
    restaurant_id: str
    items: list[OrderItem]
    total: Decimal


class CheckoutService:
    def __init__(
        self,
        get_customer: Callable[[str], CheckoutCustomer | None],
        get_cart: Callable[[str], CheckoutCart | None],
        get_restaurant: Callable[[str], RestaurantReading | None],
        get_orderable_item: Callable[[str, str], MenuItemReading | None],
        calculate_totals: CalculateTotals,
    ):
        self.get_customer = get_customer
        self.get_cart = get_cart
        self.get_restaurant = get_restaurant
        self.get_orderable_item = get_orderable_item
        self.calculate_totals = calculate_totals

    def validate_checkout(self, customer_email: str, cart_id: str) -> ValidatedCheckout:
        customer = self.get_customer(customer_email)
        if customer is None or not customer.active:
            raise InvalidCheckout("An active customer is required")

        cart = self.get_cart(customer_email)
        if cart is None or cart.cart_id != cart_id or cart.customer_id != customer.customer_id:
            raise InvalidCheckout("Active cart not found for this customer")
        if not cart.quantities:
            raise InvalidCheckout("Cart is empty")

        restaurant = self.get_restaurant(cart.restaurant_id)
        if restaurant is None or restaurant.id != cart.restaurant_id:
            raise InvalidCheckout("Cart restaurant not found")

        current_items = []
        for item_id, quantity in cart.quantities.items():
            if type(quantity) is not int or quantity <= 0:
                raise InvalidCheckout("Cart quantities must be positive integers")

            item = self.get_orderable_item(restaurant.id, item_id)
            if item is None or item.id != item_id or item.restaurant_id != restaurant.id:
                raise InvalidCheckout("Menu item not found for this restaurant")
            if not item.available:
                raise InvalidCheckout("Menu item is unavailable")

            current_items.append((item, quantity))

        snapshot = snapshot_order(
            current_items, Decimal(str(restaurant.delivery_fee)), self.calculate_totals,
        )
        if snapshot.subtotal < Decimal(str(restaurant.order_min_allowed_to_deliver)):
            raise InvalidCheckout("Cart subtotal is below the delivery minimum")

        return ValidatedCheckout(cart.cart_id, customer.customer_id, restaurant.id, snapshot.items, snapshot.total)

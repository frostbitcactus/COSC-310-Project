from datetime import datetime, timezone
from threading import Lock
from uuid import uuid4

from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.restaurant_repository import RestaurantRepository
from app.schemas.cart import CartStored
from app.schemas.menu_item import MenuItemReading
from app.schemas.order import Order
from app.schemas.restaurant import RestaurantReading
from app.schemas.users import UserReading
from app.services.menu_item_service import MenuItemService
from app.services.order_snapshot import snapshot_order
from app.services.cart_service import CartService


class InvalidCheckout(ValueError):
    pass


class OrderSaveFailed(Exception):
    pass


class CartCloseFailed(Exception):
    def __init__(self, order_id: str):
        self.order_id = order_id
        super().__init__("The order was saved, but the cart could not be closed")


class CheckoutService:
    # Serializes checkout requests handled by this server process.
    _checkout_lock = Lock()

    def __init__(
        self,
        cart_repository: CartRepository,
        order_repository: OrderRepository,
        restaurant_repository: RestaurantRepository,
        menu_service: MenuItemService,
    ):
        self.cart_repository = cart_repository
        self.cart_service = CartService(cart_repository)
        self.order_repository = order_repository
        self.restaurant_repository = restaurant_repository
        self.menu_service = menu_service

    def preview(self, customer: UserReading) -> dict:
        self.check_customer(customer)
        cart = self.check_cart(customer)
        restaurant = self.check_restaurant(cart)
        current_items = self.check_items(cart, restaurant)
        snapshot = snapshot_order(current_items, restaurant.delivery_fee)
        self.check_delivery_minimum(snapshot.subtotal, restaurant)

        return {
            "cart_id": cart.id,
            "customer_id": str(customer.email).lower(),
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "delivery_address": customer.address,
            "items": snapshot.items,
            "subtotal": snapshot.subtotal,
            "tax": snapshot.tax,
            "delivery_fee": snapshot.delivery_fee,
            "total_price": snapshot.total,
        }

    def check_customer(self, customer: UserReading) -> None:
        if not customer.active or customer.role != "customer":
            raise InvalidCheckout("An active customer is required")

    def check_cart(self, customer: UserReading) -> CartStored:
        cart = self.cart_service.get_active_cart(str(customer.email).lower())
        if cart is None or cart.status != "active":
            raise InvalidCheckout("Active cart not found")
        if not cart.items:
            raise InvalidCheckout("Cart is empty")
        return cart

    def check_restaurant(self, cart: CartStored) -> RestaurantReading:
        if cart.restaurant_id is None:
            raise InvalidCheckout("Cart restaurant not found")
        restaurant = self.restaurant_repository.get_by_id(cart.restaurant_id)
        if restaurant is None:
            raise InvalidCheckout("Cart restaurant not found")
        return restaurant

    def check_items(self, cart: CartStored, restaurant: RestaurantReading) -> list[tuple[MenuItemReading, int]]:
        current_items = []
        item_ids = set()
        for line in cart.items:
            if type(line.quantity) is not int or not 1 <= line.quantity <= 50:
                raise InvalidCheckout("Quantity must be between 1 and 50")
            if line.menu_item_id in item_ids:
                raise InvalidCheckout("Cart contains duplicate item records")
            item_ids.add(line.menu_item_id)
            item = self.menu_service.get_orderable_menu_item(restaurant.id, line.menu_item_id)
            current_items.append((item, line.quantity))
        return current_items

    def check_delivery_minimum(self, subtotal: float, restaurant: RestaurantReading) -> None:
        if subtotal < restaurant.order_min_allowed_to_deliver:
            raise InvalidCheckout("Food subtotal is below the delivery minimum")

    def create_order(self, customer: UserReading) -> Order:
        with self._checkout_lock, self.cart_repository.transaction():
            self.check_customer(customer)
            saved = self.saved_order_for_active_cart(customer)
            if saved is not None:
                cart_id, order = saved
                self.close_cart(cart_id, order.order_id)
                return order

            preview = self.preview(customer)
            order = Order(
                order_id="order-" + uuid4().hex[:15],
                customer_id=preview["customer_id"],
                restaurant_id=preview["restaurant_id"],
                creation_time=datetime.now(timezone.utc),
                total_price=preview["total_price"],
                items=preview["items"],
                restaurant_name=preview["restaurant_name"],
                delivery_address=preview["delivery_address"],
                subtotal=preview["subtotal"],
                tax=preview["tax"],
                delivery_fee=preview["delivery_fee"],
            )
            record = order.model_dump(mode="json")
            record["cart_id"] = preview["cart_id"]
            try:
                self.order_repository.save_orders([record])
            except (OSError, ValueError, TypeError) as error:
                raise OrderSaveFailed("Order could not be saved. Your cart was kept.") from error

            self.close_cart(preview["cart_id"], order.order_id)
            return order

    def saved_order_for_active_cart(self, customer: UserReading) -> tuple[str, Order] | None:
        cart = self.cart_service.get_active_cart(str(customer.email).lower())
        if cart is None:
            return None
        for record in self.order_repository.load_orders():
            if record.get("cart_id") == cart.id:
                return cart.id, Order.model_validate(record)
        return None

    def close_cart(self, cart_id: str, order_id: str) -> None:
        try:
            self.cart_service.close_cart(cart_id)
        except (OSError, ValueError) as error:
            raise CartCloseFailed(order_id) from error

from collections import Counter

from app.repositories.order_repository import OrderRepository
from app.schemas.report import RestaurantRevenue, StatusCount, TopMenuItem
from app.services.order_status import canonical_status


class ReportService:
    def __init__(self, order_repository: OrderRepository):
        self.order_repository = order_repository

    def revenue_by_restaurant(self) -> list[RestaurantRevenue]:
        revenue = Counter()
        names = {}
        for order in self.order_repository.load_orders():
            if order["order_status"] != "delivered":
                continue
            revenue[order["restaurant_id"]] += order["total_price"]
            names[order["restaurant_id"]] = order.get("restaurant_name")
        rows = [
            RestaurantRevenue(restaurant_id=restaurant_id, restaurant_name=names[restaurant_id], revenue=round(total, 2))
            for restaurant_id, total in revenue.items()
        ]
        return sorted(rows, key=lambda row: (-row.revenue, row.restaurant_name or "", row.restaurant_id))

    def top_menu_items(self) -> list[TopMenuItem]:
        quantities = Counter()
        names = {}
        for order in self.order_repository.load_orders():
            if order["order_status"] == "cancelled":
                continue
            for item in order["items"]:
                quantities[item["item_id"]] += item["quantity"]
                names[item["item_id"]] = item["name"]
        rows = [
            TopMenuItem(item_id=item_id, name=names[item_id], quantity=quantity)
            for item_id, quantity in quantities.items()
        ]
        return sorted(rows, key=lambda row: (-row.quantity, row.name, row.item_id))

    def order_counts_by_status(self) -> list[StatusCount]:
        counts = Counter(canonical_status(order["order_status"]) for order in self.order_repository.load_orders())
        rows = [StatusCount(status=status, count=count) for status, count in counts.items()]
        return sorted(rows, key=lambda row: (-row.count, row.status))

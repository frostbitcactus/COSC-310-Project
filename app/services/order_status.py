"""Order lifecycle rules shared by order and delivery services.

`confirmed` is a read-compatible M2 alias for `accepted`. New updates use
`accepted`. Delivery-only steps require the internal delivery adapter.
"""
from typing import Literal

OrderStatus = Literal[
    "placed", "accepted", "confirmed", "preparing", "ready_for_pickup",
    "out_for_delivery", "delivered", "cancelled",
]

NEXT_STATUS = {
    "placed": "accepted", "accepted": "preparing", "preparing": "ready_for_pickup",
    "ready_for_pickup": "out_for_delivery", "out_for_delivery": "delivered",
}
DELIVERY_TRANSITIONS = {
    ("ready_for_pickup", "out_for_delivery"), ("out_for_delivery", "delivered"),
}


def canonical_status(status: str) -> str:
    return "accepted" if status == "confirmed" else status


def can_transition(current: str, new: str, actor, *, delivery: bool = False) -> bool:
    role = actor if isinstance(actor, str) else getattr(actor, "role", None)
    current = canonical_status(current)
    if current in {"delivered", "cancelled"} or new == "confirmed":
        return False
    if delivery:
        return role in {"restaurant_manager", "admin"} and (current, new) in DELIVERY_TRANSITIONS
    if (current, new) in DELIVERY_TRANSITIONS:
        return False
    if new == "cancelled":
        return (current == "placed" and role in {"customer", "restaurant_manager", "admin"}) or (
            current == "accepted" and role in {"restaurant_manager", "admin"}
        )
    return role in {"restaurant_manager", "admin"} and NEXT_STATUS.get(current) == new

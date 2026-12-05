from fastapi import APIRouter, Depends

from app.core.config import get_orders_path
from app.repositories.order_repository import OrderRepository
from app.routes.auth_router import get_current_admin
from app.schemas.report import RestaurantRevenue, StatusCount, TopMenuItem
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"], dependencies=[Depends(get_current_admin)])

ADMIN_ERRORS = {
    401: {"description": "Sign-in required"},
    403: {"description": "Only admins can view reports"},
}


def get_report_service() -> ReportService:
    return ReportService(OrderRepository(get_orders_path()))


@router.get(
    "/revenue-by-restaurant", response_model=list[RestaurantRevenue],
    summary="Revenue by restaurant",
    description="Total price of delivered orders for each restaurant, highest first. Cancelled and undelivered "
                "orders are not counted. Ties are sorted by restaurant name, then ID. No delivered orders returns an empty list.",
    responses=ADMIN_ERRORS,
)
def revenue_by_restaurant(service: ReportService = Depends(get_report_service)) -> list[RestaurantRevenue]:
    return service.revenue_by_restaurant()


@router.get(
    "/top-menu-items", response_model=list[TopMenuItem],
    summary="Most-ordered menu items",
    description="Quantity ordered of each menu item across all orders that are not cancelled, highest first. "
                "Ties are sorted by item name, then ID. No orders returns an empty list.",
    responses=ADMIN_ERRORS,
)
def top_menu_items(service: ReportService = Depends(get_report_service)) -> list[TopMenuItem]:
    return service.top_menu_items()


@router.get(
    "/order-counts", response_model=list[StatusCount],
    summary="Order counts by status",
    description="Number of saved orders in each status, highest first. Ties are sorted by status name. "
                "No orders returns an empty list.",
    responses=ADMIN_ERRORS,
)
def order_counts(service: ReportService = Depends(get_report_service)) -> list[StatusCount]:
    return service.order_counts_by_status()

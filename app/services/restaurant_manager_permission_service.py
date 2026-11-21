from app.schemas.users import UserReading


class RestaurantAuthenticationRequired(Exception):
    pass


class RestaurantPermissionDenied(Exception):
    pass


class RestaurantManagerPermissionService:
    def _require_active_manager(
        self, manager: UserReading | None, action: str
    ) -> UserReading:
        if manager is None:
            raise RestaurantAuthenticationRequired(
                "Authentication is required."
            )

        if not manager.active:
            raise RestaurantPermissionDenied(
                f"Inactive users cannot {action} restaurants."
            )

        if manager.role != "restaurant_manager":
            raise RestaurantPermissionDenied(
                f"Only restaurant managers can {action} restaurants."
            )

        return manager

    def authorize_create_restaurant(
        self, restaurant_manager: UserReading | None
    ) -> None:
        manager = self._require_active_manager(
            restaurant_manager, "create"
        )

        if manager.restaurant_id is not None:
            raise RestaurantPermissionDenied(
                "A restaurant manager can only create one restaurant."
            )

    def authorize_update_restaurant(
        self,
        restaurant_manager: UserReading | None,
        restaurant_id: str,
    ) -> None:
        manager = self._require_active_manager(
            restaurant_manager, "modify"
        )

        if manager.restaurant_id != restaurant_id:
            raise RestaurantPermissionDenied(
                "You cannot modify a restaurant you do not manage."
            )
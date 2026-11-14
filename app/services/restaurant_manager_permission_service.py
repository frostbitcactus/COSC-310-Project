from app.schemas.restaurant_manager import RestaurantManagerReading

class RestaurantAuthenticationRequired(Exception):
    pass

class RestaurantPermissionDenied(Exception):
    pass

class RestaurantManagerPermissionService:
    def authorize_create_restaurant(self, restaurant_manager: RestaurantManagerReading | None) -> None:
        if restaurant_manager is None:
            raise RestaurantAuthenticationRequired("Authentication is required.")

        if not restaurant_manager.active:
            raise RestaurantPermissionDenied("Inactive users cannot create restaurants.")

        if restaurant_manager.role != "restaurant_manager":
            raise RestaurantPermissionDenied("Only restaurant managers can create restaurants.")

        if restaurant_manager.restaurant_id is not None:
            raise RestaurantPermissionDenied("A restaurant manager can only create one restaurant.")

    def authorize_update_restaurant(self, restaurant_manager: RestaurantManagerReading | None, restaurant_id: str) -> None:
        if restaurant_manager is None:
            raise RestaurantAuthenticationRequired("Authentication is required.")

        if not restaurant_manager.active:
            raise RestaurantPermissionDenied("Inactive users cannot modify restaurants.")

        if restaurant_manager.role != "restaurant_manager":
            raise RestaurantPermissionDenied("Only restaurant managers can modify restaurants.")

        if restaurant_manager.restaurant_id != restaurant_id:
            raise RestaurantPermissionDenied("You cannot modify a restaurant you do not manage.")

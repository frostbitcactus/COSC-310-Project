const API_BASE_URL = "";

const params = new URLSearchParams(window.location.search);
const USE_MOCKS = params.get("mock") === "true";


export async function getRestaurants({ name = "", cuisine = "" } = {}) {
    const query = new URLSearchParams();

    if (name.trim()) {
        query.set("name", name.trim());
    }

    if (cuisine && cuisine !== "all") {
        query.set("cuisine", cuisine);
    }

    const url = USE_MOCKS
        ? "./mocks/restaurants.json"
        : `${API_BASE_URL}/restaurants${query.toString() ? "?" + query.toString() : ""}`;

    const response = await fetch(url);

    if (!response.ok) {
        throw new Error("Failed to load restaurants");
    }

    const restaurants = await response.json();

    if (USE_MOCKS) {
        return restaurants.filter(restaurant => {
            const matchesName = restaurant.name
                ?.toLowerCase()
                .includes(name.trim().toLowerCase()) ?? false;

            const matchesCuisine = !cuisine || cuisine === "all" ||
                restaurant.cuisine?.toLowerCase() === cuisine.toLowerCase();

            return matchesName && matchesCuisine;
        });
    }

    return restaurants;
}


export async function getRestaurantById(restaurantId) {

    if (USE_MOCKS) {

        const restaurants = await getRestaurants();

        return restaurants.find(
            restaurant => restaurant.id === restaurantId
        );
    }

    const response = await fetch(
        `${API_BASE_URL}/restaurants/${restaurantId}`
    );

    if (!response.ok) {
        throw new Error("Restaurant not found");
    }

    return await response.json();
}


export class NotFoundError extends Error { }


export async function getMenu(restaurantId) {

    if (USE_MOCKS) {

        const restaurant = await getRestaurantById(restaurantId);

        if (!restaurant) {
            throw new NotFoundError("Restaurant not found");
        }

        const response = await fetch("./mocks/menu_items.json");

        if (!response.ok) {
            throw new Error("Failed to load menu");
        }

        const items = await response.json();

        return items.filter(
            item => item.restaurant_id === restaurantId
        );
    }

    const response = await fetch(
        `${API_BASE_URL}/restaurants/${encodeURIComponent(restaurantId)}/menu`
    );

    if (response.status === 404) {
        throw new NotFoundError("Restaurant not found");
    }

    if (!response.ok) {
        throw new Error("Failed to load menu");
    }

    return await response.json();
}


export async function getMenuItem(restaurantId, itemId) {

    if (USE_MOCKS) {

        const items = await getMenu(restaurantId);

        const item = items.find(
            menuItem => menuItem.id === itemId
        );

        if (!item) {
            throw new NotFoundError("Menu item not found");
        }

        return item;
    }

    const response = await fetch(
        `${API_BASE_URL}/restaurants/${encodeURIComponent(restaurantId)}/menu/${encodeURIComponent(itemId)}`
    );

    if (response.status === 404) {
        const body = await response.json().catch(() => ({}));
        throw new NotFoundError(body.detail || "Menu item not found");
    }

    if (!response.ok) {
        throw new Error("Failed to load menu item");
    }

    return await response.json();
}


export function isMockMode() {
    return USE_MOCKS;
}
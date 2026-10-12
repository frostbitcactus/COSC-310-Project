const API_BASE_URL = "";

const params = new URLSearchParams(window.location.search);
const USE_MOCKS = params.get("mock") === "true";


export async function getRestaurants() {

    const url = USE_MOCKS
        ? "./mocks/restaurants.json"
        : `${API_BASE_URL}/restaurants`;

    const response = await fetch(url);

    if (!response.ok) {
        throw new Error("Failed to load restaurants");
    }

    return await response.json();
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


export class NotFoundError extends Error {}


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


export function isMockMode() {
    return USE_MOCKS;
}
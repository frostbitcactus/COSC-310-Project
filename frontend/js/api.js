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


export async function addCartItem(restaurantId, itemId, quantity = 1) {
    if (USE_MOCKS) {
        return {
            id: "mock-cart",
            customer_email: getSignedInEmail(),
            restaurant_id: restaurantId,
            items: [{ menu_item_id: itemId, quantity }],
            status: "active"
        };
    }

    const customerEmail = getSignedInEmail();
    if (!customerEmail) {
        throw new Error("Sign in to add items to your cart.");
    }

    const response = await fetch(`${API_BASE_URL}/cart/items`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-Customer-Email": customerEmail
        },
        body: JSON.stringify({
            restaurant_id: restaurantId,
            menu_item_id: itemId,
            quantity
        })
    });

    if (response.status === 401) {
        throw new Error("Sign in to add items to your cart.");
    }

    if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "Could not add the item to the cart.");
    }

    return await response.json();
}


export function getSignedInEmail() {
    if (typeof sessionStorage === "undefined") {
        return "";
    }
    return sessionStorage.getItem("customerEmail") || "";
}


export function isMockMode() {
    return USE_MOCKS;
}
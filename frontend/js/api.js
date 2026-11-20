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


export function isMockMode() {
    return USE_MOCKS;
}


export function getSignedInEmail() {
    if (typeof sessionStorage === "undefined") {
        return "";
    }
    return sessionStorage.getItem("customerEmail") || "";
}


export async function getCart() {
    const customerEmail = getSignedInEmail();
    if (!customerEmail) {
        throw new Error("Sign in to view your cart.");
    }

    if (USE_MOCKS) {
        return {
            cart_id: "mock-cart",
            restaurant_id: null,
            items: [],
            subtotal: "0.00",
            tax: "0.00",
            delivery_fee: "0.00",
            total: "0.00"
        };
    }

    const response = await fetch(`${API_BASE_URL}/cart`, {
        headers: { "X-Customer-Email": customerEmail }
    });

    if (response.status === 401) {
        throw new Error("Sign in to view your cart.");
    }
    if (response.status === 404) {
        return {
            cart_id: null,
            restaurant_id: null,
            items: [],
            subtotal: "0.00",
            tax: "0.00",
            delivery_fee: "0.00",
            total: "0.00"
        };
    }
    if (!response.ok) {
        throw new Error("Could not load your cart.");
    }
    return await response.json();
}


async function updateCart(path, method, body) {
    const customerEmail = getSignedInEmail();
    if (!customerEmail) {
        throw new Error("Sign in to change your cart.");
    }

    const options = {
        method,
        headers: { "X-Customer-Email": customerEmail }
    };
    if (body !== undefined) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    const response = await fetch(`${API_BASE_URL}${path}`, options);
    if (!response.ok) {
        const detail = await response.json().catch(() => ({}));
        throw new Error(detail.detail || "Could not update your cart.");
    }
    return await response.json();
}


export async function updateCartItem(itemId, quantity) {
    return updateCart(
        `/cart/items/${encodeURIComponent(itemId)}`,
        "PATCH",
        { quantity }
    );
}


export async function removeCartItem(itemId) {
    return updateCart(
        `/cart/items/${encodeURIComponent(itemId)}`,
        "DELETE"
    );
}


export async function clearCart() {
    return updateCart("/cart", "DELETE");
}
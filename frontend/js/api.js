const API_BASE_URL = "";

const params = new URLSearchParams(globalThis.window?.location?.search ?? "");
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

const SESSION_KEY = "pakd.session";

let signedOutHandler = () => {
    window.location.href = "./login.html";
};


export class ApiError extends Error {

    constructor(message, status) {
        super(message);
        this.status = status;
    }
}


export function onSignedOut(handler) {
    signedOutHandler = handler;
}


export function saveSession(tokenResponse, now = Date.now()) {

    const session = {
        access_token: tokenResponse.access_token,
        expires_at: now + tokenResponse.expires_in * 1000,
        user: tokenResponse.user,
    };

    localStorage.setItem(SESSION_KEY, JSON.stringify(session));

    return session;
}


export function clearSession() {
    globalThis.localStorage?.removeItem(SESSION_KEY);
}


export function getSession(now = Date.now()) {

    let session = null;

    try {
        session = JSON.parse(localStorage.getItem(SESSION_KEY));
    } catch {
        session = null;
    }

    if (!session || !session.access_token || !(session.expires_at > now)) {
        clearSession();
        return null;
    }

    return session;
}


export function getSignedInUser() {
    return getSession()?.user ?? null;
}


export function getSignedInRole() {
    return getSignedInUser()?.role ?? null;
}


export function requireSignIn(roles = null) {

    const user = getSignedInUser();

    if (!user || (roles && !roles.includes(user.role))) {
        signedOutHandler();
        return null;
    }

    return user;
}


export async function apiRequest(path, options = {}) {

    const session = getSession();
    const headers = {...(options.headers ?? {})};
    let body = options.body;

    if (body !== undefined && typeof body !== "string") {
        body = JSON.stringify(body);
        headers["Content-Type"] = "application/json";
    }

    if (session) {
        headers.Authorization = `Bearer ${session.access_token}`;
    }

    const response = await fetch(`${API_BASE_URL}${path}`, {...options, headers, body});

    if (response.status === 401 && session) {
        clearSession();
        signedOutHandler();
    }

    return response;
}


async function errorMessage(response, fallback) {

    const body = await response.json().catch(() => ({}));

    if (typeof body.detail === "string") {
        return body.detail;
    }

    if (Array.isArray(body.detail) && body.detail.length > 0) {
        const [problem] = body.detail;
        const field = problem.loc?.[problem.loc.length - 1];
        return field ? `${field}: ${problem.msg}` : problem.msg;
    }

    return fallback;
}


export async function login(email, password) {

    const response = await apiRequest("/auth/login", {
        method: "POST",
        body: {email, password},
    });

    if (!response.ok) {
        throw new ApiError(await errorMessage(response, "Could not sign in."), response.status);
    }

    return saveSession(await response.json()).user;
}


export async function registerCustomer(details) {

    const response = await apiRequest("/auth/register", {
        method: "POST",
        body: details,
    });

    if (!response.ok) {
        throw new ApiError(await errorMessage(response, "Could not create the account."), response.status);
    }

    return await response.json();
}


export function logout() {
    clearSession();
    signedOutHandler();
}




export function getSignedInEmail() {

    const user = getSignedInUser();

    return user?.role === "customer" ? user.email : "";

}



export async function addCartItem(restaurantId, itemId, quantity = 1) {

    if (!getSignedInEmail()) {

        throw new Error("Sign in as a customer to add items to your cart.");

    }

    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 50) {

        throw new Error("Choose a quantity from 1 to 50.");

    }

    const response = await apiRequest("/cart/items", {

        method: "POST",

        body: {restaurant_id: restaurantId, menu_item_id: itemId, quantity}

    });

    if (!response.ok) {

        throw new ApiError(await errorMessage(response, "Could not add the item to the cart."), response.status);

    }

    return await response.json();

}


export async function getCart() {
    if (!getSignedInEmail()) {
        throw new Error("Sign in as a customer to view your cart.");
    }
    const response = await apiRequest("/cart");
    if (response.status === 404) {
        return {cart_id: null, restaurant_id: null, items: [], subtotal: "0.00",
            tax: "0.00", delivery_fee: "0.00", total: "0.00"};
    }
    if (!response.ok) {
        throw new ApiError(await errorMessage(response, "Could not load your cart."), response.status);
    }
    return await response.json();
}


async function updateCart(path, method, body) {
    if (!getSignedInEmail()) {
        throw new Error("Sign in as a customer to change your cart.");
    }

    const response = await apiRequest(path, {method, body});
    if (!response.ok) {
        throw new ApiError(await errorMessage(response, "Could not update your cart."), response.status);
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

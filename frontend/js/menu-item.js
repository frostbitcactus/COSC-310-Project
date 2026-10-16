import {
    getMenuItem,
    getRestaurantById,
    isMockMode,
    NotFoundError
} from "./api.js";


async function loadMenuItem() {

    const status =
        document.getElementById("item-status");

    const params =
        new URLSearchParams(window.location.search);

    const restaurantId =
        params.get("restaurant_id");

    const itemId =
        params.get("item_id");


    if (!restaurantId || !itemId) {

        status.textContent =
            "A restaurant ID and a menu item ID are both required.";

        return;
    }


    document.getElementById("back-link").href =
        `./menu.html?restaurant_id=${encodeURIComponent(restaurantId)}${mockParameter()}`;


    try {

        const item =
            await getMenuItem(restaurantId, itemId);

        displayItem(item);

        status.textContent = "";

        showRestaurantName(restaurantId);

    } catch (error) {

        status.textContent =
            error instanceof NotFoundError
                ? `${error.message}.`
                : "Could not load menu item.";

        console.error(error);
    }
}


function displayItem(item) {

    document.title =
        item.name;

    document.getElementById("item-name").textContent =
        item.name;

    document.getElementById("item-category").textContent =
        item.menu_category;

    document.getElementById("item-description").textContent =
        item.description;


    const price =
        document.getElementById("item-price");

    price.textContent =
        formatMoney(item.discounted_price);


    if (item.is_discounted) {

        const originalPrice =
            document.createElement("s");

        originalPrice.className =
            "original-price";

        originalPrice.textContent =
            formatMoney(item.original_price);

        price.append(" ", originalPrice);
    }


    const availability =
        document.getElementById("item-availability");

    availability.className =
        item.available
            ? "availability available"
            : "availability unavailable-badge";

    availability.textContent =
        item.available
            ? "Available"
            : "Unavailable";


    document.getElementById("item-details").hidden =
        false;
}


async function showRestaurantName(restaurantId) {

    try {

        const restaurant =
            await getRestaurantById(restaurantId);

        if (restaurant) {

            document.getElementById("item-restaurant").textContent =
                `From ${restaurant.name.trim()}`;
        }

    } catch (error) {

        console.error(error);
    }
}


function formatMoney(value) {

    return `$${Number(value).toFixed(2)}`;
}


function mockParameter() {

    return isMockMode()
        ? "&mock=true"
        : "";
}


loadMenuItem();

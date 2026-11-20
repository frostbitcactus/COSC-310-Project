import {
    getMenu,
    getRestaurantById,
    isMockMode,
    NotFoundError,
    addCartItem,
    getSignedInEmail
} from "./api.js";


async function loadMenu() {

    const status =
        document.getElementById("menu-status");

    const restaurantId =
        new URLSearchParams(window.location.search)
            .get("restaurant_id");


    if (!restaurantId) {

        status.textContent =
            "No restaurant ID provided.";

        return;
    }


    document.getElementById("back-link").href =
        `./restaurant.html?restaurant_id=${encodeURIComponent(restaurantId)}${mockParameter()}`;


    try {

        const items =
            await getMenu(restaurantId);

        showRestaurantName(restaurantId);

        displayMenu(items, restaurantId);

    } catch (error) {

        status.textContent =
            error instanceof NotFoundError
                ? "Restaurant not found."
                : "Could not load menu.";

        console.error(error);
    }
}


async function showRestaurantName(restaurantId) {

    try {

        const restaurant =
            await getRestaurantById(restaurantId);

        if (restaurant) {

            document.getElementById("menu-title").textContent =
                `${restaurant.name} Menu`;
        }

    } catch (error) {

        console.error(error);
    }
}


function displayMenu(items, restaurantId) {

    const status =
        document.getElementById("menu-status");

    const menuList =
        document.getElementById("menu-list");


    menuList.textContent = "";


    if (items.length === 0) {

        status.textContent =
            "This restaurant has no menu items yet.";

        return;
    }


    status.textContent = "";


    for (const item of items) {

        menuList.appendChild(
            createMenuItem(item, restaurantId)
        );
    }
}


export function createMenuItem(item, restaurantId) {

    const listItem =
        document.createElement("li");

    listItem.className =
        item.available
            ? "menu-item"
            : "menu-item unavailable";


    const link =
        document.createElement("a");

    link.className =
        "menu-item-link";

    link.href =
        `./menu-item.html?restaurant_id=${encodeURIComponent(restaurantId)}`
        + `&item_id=${encodeURIComponent(item.id)}${mockParameter()}`;


    const name =
        document.createElement("h3");

    name.textContent =
        item.name;


    const price =
        document.createElement("p");

    price.className =
        "menu-item-price";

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
        document.createElement("span");

    availability.className =
        item.available
            ? "availability available"
            : "availability unavailable-badge";

    availability.textContent =
        item.available
            ? "Available"
            : "Unavailable";


    link.append(
        name,
        price,
        availability
    );

    listItem.appendChild(link);

    if (item.available) {
        const button = document.createElement("button");
        button.type = "button";
        button.className = "menu-add-button";
        button.textContent = getSignedInEmail()
            ? "Add to cart"
            : "Sign in to add";
        button.disabled = !getSignedInEmail();

        button.addEventListener("click", async () => {
            button.disabled = true;
            try {
                await addCartItem(restaurantId, item.id, 1);
                button.textContent = "Added";
                button.disabled = false;
            } catch (error) {
                button.textContent = error.message;
                button.disabled = false;
            }
        });

        listItem.appendChild(button);
    }


    return listItem;
}


function formatMoney(value) {

    return `$${Number(value).toFixed(2)}`;
}


function mockParameter() {

    return isMockMode()
        ? "&mock=true"
        : "";
}


if (typeof document !== "undefined") { loadMenu(); }

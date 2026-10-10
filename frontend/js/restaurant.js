
import { getRestaurantById } from "./api.js";


async function loadRestaurant() {

    const params =
        new URLSearchParams(window.location.search);

    const restaurantId =
        params.get("restaurant_id");

    const errorMessage =
        document.getElementById("error");

    const restaurantName =
        document.getElementById("restaurant-name");

    const menuLink =
        document.getElementById("menu-link");


    if (!restaurantId) {

        restaurantName.textContent = "";

        errorMessage.textContent =
            "No restaurant ID provided.";

        return;
    }


    try {

        const restaurant =
            await getRestaurantById(restaurantId);


        if (!restaurant) {

            restaurantName.textContent = "";

            errorMessage.textContent =
                "Restaurant not found.";

            return;
        }


        document.getElementById(
            "restaurant-name"
        ).textContent = restaurant.name;


        document.getElementById(
            "restaurant-id"
        ).textContent =
            `ID: ${restaurant.id}`;


        document.getElementById(
            "restaurant-cuisine"
        ).textContent =
            `Cuisine: ${restaurant.cuisine}`;


        document.getElementById(
            "restaurant-address"
        ).textContent =
            `Address: ${restaurant.address}`;


        menuLink.href =
            `./menu.html?restaurant_id=${encodeURIComponent(restaurant.id)}`;

        menuLink.hidden = false;


    } catch (error) {

        restaurantName.textContent = "";

        if (error.status === 404 ||
            error.response?.status === 404 ||
            /\b404\b/.test(error.message || "")) {

            errorMessage.textContent =
                "Restaurant not found.";

        } else {

            errorMessage.textContent =
                "Could not load restaurant.";

        }

        console.error(error);
    }
}


loadRestaurant();

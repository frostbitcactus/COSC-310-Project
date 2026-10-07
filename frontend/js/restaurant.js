import { getRestaurantById } from "./api.js";


async function loadRestaurant() {

    const params =
        new URLSearchParams(window.location.search);

    const restaurantId =
        params.get("restaurant_id");


    if (!restaurantId) {

        document.getElementById("error").textContent =
            "No restaurant ID provided.";

        return;
    }


    try {

        const restaurant =
            await getRestaurantById(restaurantId);


        if (!restaurant) {

            document.getElementById("error").textContent =
                "Restaurant not found.";

            return;
        }


        document.getElementById(
            "restaurant-name"
        ).textContent = restaurant.name;


        document.getElementById(
            "restaurant-cuisine"
        ).textContent =
            `Cuisine: ${restaurant.cuisine}`;


        document.getElementById(
            "restaurant-address"
        ).textContent =
            `Address: ${restaurant.address}`;


    } catch (error) {

        document.getElementById("error").textContent =
            "Could not load restaurant.";

        console.error(error);
    }
}


loadRestaurant();
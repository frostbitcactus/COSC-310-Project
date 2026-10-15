const params = new URLSearchParams(window.location.search);
const restaurantId = params.get("restaurant_id");

async function loadRestaurant() {
    if (!restaurantId) {
        document.getElementById("restaurant-name").textContent =
            "Restaurant not found";

        document.getElementById("error").textContent =
            "No restaurant selected.";

        return;
    }

    try {
        const response = await fetch(
            `/restaurants/${encodeURIComponent(restaurantId)}`
        );

        if (response.status === 404) {
            document.getElementById("restaurant-name").textContent =
                "Restaurant not found";

            document.getElementById("error").textContent =
                "Restaurant not found.";

            return;
        }

        if (!response.ok) {
            document.getElementById("restaurant-name").textContent =
                "Could not load restaurant";

            document.getElementById("error").textContent =
                "Something went wrong. Please try again.";

            return;
        }

        const restaurant = await response.json();

        document.getElementById("restaurant-name").textContent =
            restaurant.name;

        document.getElementById("restaurant-id").textContent =
            `ID: ${restaurant.id}`;

        document.getElementById("restaurant-cuisine").textContent =
            `Cuisine: ${restaurant.cuisine}`;

        document.getElementById("restaurant-address").textContent =
            `Address: ${restaurant.address}`;

        document.getElementById("restaurant-rating").textContent =
            `Rating: ${restaurant.rating}`;

        document.getElementById("restaurant-delivery").textContent =
            `Delivery: ${restaurant.delivery_time_min}-${restaurant.delivery_time_max} min`;

        const menuLink = document.getElementById("menu-link");

        menuLink.href =
            `menu.html?restaurant_id=${encodeURIComponent(restaurant.id)}`;

        menuLink.hidden = false;

    } catch (error) {
        document.getElementById("restaurant-name").textContent =
            "Could not load restaurant";

        document.getElementById("error").textContent =
            "Please try again.";
    }
}

loadRestaurant();
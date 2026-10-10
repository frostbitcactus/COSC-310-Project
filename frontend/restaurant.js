
const details = document.getElementById("restaurant-details");

const params = new URLSearchParams(window.location.search);
const restaurantId = params.get("id");

async function loadRestaurant() {
    if (!restaurantId) {
        details.textContent = "Restaurant not found.";
        return;
    }

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/restaurants/${encodeURIComponent(restaurantId)}`
        );

        if (response.status === 404) {
            details.textContent = "Restaurant not found.";
            return;
        }

        if (!response.ok) {
            throw new Error("Failed to load restaurant");
        }

        const restaurant = await response.json();

        details.innerHTML = `
            <h2 id="restaurant-name"></h2>
            <p>ID: <span id="restaurant-id"></span></p>
            <p>Cuisine: <span id="restaurant-cuisine"></span></p>
            <p>Address: <span id="restaurant-address"></span></p>
            <a id="menu-link">Browse Menu →</a>
        `;

        document.getElementById("restaurant-name").textContent = restaurant.name;
        document.getElementById("restaurant-id").textContent = restaurant.id;
        document.getElementById("restaurant-cuisine").textContent = restaurant.cuisine;
        document.getElementById("restaurant-address").textContent = restaurant.address;

        document.getElementById("menu-link").href =
            `menu.html?restaurant_id=${encodeURIComponent(restaurant.id)}`;

    } catch (error) {
        details.textContent = "Could not load restaurant details.";
        console.error(error);
    }
}

loadRestaurant();

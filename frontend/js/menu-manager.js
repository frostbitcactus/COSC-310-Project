export async function setupMenuManager(document, request = fetch) {
    const restaurantSelect = document.getElementById("manager-restaurant");
    const itemSelect = document.getElementById("manager-item");
    const addLink = document.getElementById("add-menu-item");
    const editLink = document.getElementById("edit-menu-item");
    const status = document.getElementById("manager-status");
    const reloadButton = document.getElementById("reload-restaurants");
    let restaurants = [];
    let items = [];
    let menuRequest = 0;

    function resetSelect(select, placeholder) {
        const option = document.createElement("option");
        option.value = "";
        option.textContent = placeholder;
        select.replaceChildren(option);
        select.value = "";
        select.disabled = true;
    }

    function addOption(select, record) {
        const option = document.createElement("option");
        option.value = record.id;
        option.textContent = record.name;
        select.append(option);
    }

    function hideLink(link) {
        link.hidden = true;
        link.removeAttribute("href");
    }

    async function readJson(url) {
        const response = await request(url);
        if (!response.ok) throw new Error("The server could not load the data. Please try again.");
        return response.json();
    }

    async function readList(url) {
        const data = await readJson(url);
        if (!Array.isArray(data)) throw new Error("The server returned an unexpected response.");
        return data;
    }

    async function loadMenu() {
        // Ignore an older response if the restaurant changes while it is loading.
        const currentRequest = ++menuRequest;
        const restaurantId = restaurantSelect.value;
        items = [];
        hideLink(addLink);
        hideLink(editLink);
        resetSelect(itemSelect, "Choose a menu item");
        status.textContent = "";
        if (!restaurants.some(restaurant => restaurant.id === restaurantId)) return;
        const params = new URLSearchParams({restaurant_id: restaurantId});
        addLink.href = `./menu-item-form.html?${params}`;
        addLink.hidden = false;
        status.textContent = "Loading menu items...";
        try {
            const data = await readList(`/restaurants/${encodeURIComponent(restaurantId)}/menu`);
            if (currentRequest !== menuRequest) return;
            items = data.filter(item => item.restaurant_id === restaurantId);
            for (const item of items) addOption(itemSelect, item);
            itemSelect.disabled = items.length === 0;
            status.textContent = items.length ? "Choose an item to edit, or add a new item."
                : "This restaurant has no menu items yet. You can add the first one.";
        } catch (error) {
            if (currentRequest === menuRequest) status.textContent = `Unable to load menu items. ${error.message}`;
        }
    }

    itemSelect.addEventListener("change", () => {
        hideLink(editLink);
        const item = items.find(item => item.id === itemSelect.value);
        if (!item) return;
        const params = new URLSearchParams({restaurant_id: restaurantSelect.value, item_id: item.id});
        editLink.href = `./menu-item-form.html?${params}`;
        editLink.hidden = false;
    });
    restaurantSelect.addEventListener("change", loadMenu);

    async function loadRestaurants() {
        ++menuRequest;
        restaurants = [];
        items = [];
        hideLink(addLink);
        hideLink(editLink);
        resetSelect(restaurantSelect, "Choose a restaurant");
        resetSelect(itemSelect, "Choose a menu item");
        reloadButton.disabled = true;
        status.textContent = "Loading your restaurant...";
        try {
            const manager = await readJson("/auth/me");
            if (!manager.restaurant_id) {
                status.textContent = "You do not manage a restaurant yet. Create a restaurant first, then reload.";
                return;
            }
            restaurants = (await readList("/restaurants"))
                .filter(restaurant => restaurant.id === manager.restaurant_id);
            if (!restaurants.length) {
                status.textContent = "Your restaurant could not be found. Please reload.";
                return;
            }
            addOption(restaurantSelect, restaurants[0]);
            restaurantSelect.value = restaurants[0].id;
            restaurantSelect.disabled = false;
            await loadMenu();
        } catch (error) {
            status.textContent = `Unable to load restaurants. ${error.message}`;
        } finally {
            reloadButton.disabled = false;
        }
    }

    reloadButton.addEventListener("click", loadRestaurants);
    await loadRestaurants();
}

if (typeof document !== "undefined") {
    const {apiRequest} = await import("./api.js");
    setupMenuManager(document, apiRequest);
}

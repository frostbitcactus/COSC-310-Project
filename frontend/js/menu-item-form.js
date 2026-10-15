import {createMenuApi} from "./menu-item-api.js";
import {readItemValues} from "./menu-item-values.js";

export async function setupMenuItemForm(document, search, api = createMenuApi()) {
    const params = new URLSearchParams(search);
    const restaurantId = params.get("restaurant_id");
    const form = document.getElementById("menu-item-form");
    const fields = document.getElementById("form-fields");
    const status = document.getElementById("form-status");
    const saveButton = document.getElementById("save-item");
    const category = document.getElementById("menu-category");
    let saving = false;
    let created = false;

    function showStatus(message, error = false) {
        status.textContent = message;
        status.dataset.error = String(error);
    }

    function showItem(item) {
        document.getElementById("item-name").value = item.name;
        category.value = item.menu_category;
        document.getElementById("original-price").value = item.original_price;
        document.getElementById("item-description").value = item.description;
        document.getElementById("discount-fraction").value = item.discount_fraction;
        document.getElementById("picture-path").value = item.picture_path;
        document.getElementById("available").checked = item.available;
    }

    if (!restaurantId || params.has("item_id")) {
        document.getElementById("restaurant-name").textContent = "";
        showStatus("Open this add form with a restaurant ID. Editing is not available in this task.", true);
        return;
    }

    document.getElementById("form-title").textContent = "Add menu item";
    saveButton.textContent = "Add item";
    const backLink = document.getElementById("back-to-restaurant");
    backLink.href = `./restaurant.html?restaurant_id=${encodeURIComponent(restaurantId)}`;
    backLink.hidden = false;

    try {
        const restaurant = await api.getRestaurant(restaurantId);
        document.getElementById("restaurant-name").textContent = restaurant.name;
        if (!restaurant.menu_categories.length) {
            throw new Error("This restaurant needs a menu category before you can save an item.");
        }
        for (const name of restaurant.menu_categories) {
            const option = document.createElement("option");
            option.value = name;
            option.textContent = name;
            category.append(option);
        }
        fields.disabled = false;
        showStatus("");
    } catch (error) {
        showStatus(`Unable to load the form. ${error.message}`, true);
        return;
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();
        if (saving || created) return;
        try {
            const values = readItemValues({
                name: document.getElementById("item-name").value,
                menu_category: category.value,
                original_price: document.getElementById("original-price").value,
                description: document.getElementById("item-description").value,
                discount_fraction: document.getElementById("discount-fraction").value,
                picture_path: document.getElementById("picture-path").value,
                available: document.getElementById("available").checked,
            });
            saving = true;
            fields.disabled = true;
            showStatus("Saving...");
            const saved = await api.saveItem(restaurantId, null, values);
            showItem(saved);
            created = true;
            showStatus("Menu item added.");
            if (created) {
                const nextLink = document.getElementById("next-item");
                nextLink.href = `./menu-item-form.html?restaurant_id=${encodeURIComponent(restaurantId)}`;
                nextLink.hidden = false;
            }
        } catch (error) {
            showStatus(`Unable to save. ${error.message}`, true);
        } finally {
            saving = false;
            fields.disabled = created;
        }
    });
}

if (typeof document !== "undefined") {
    setupMenuItemForm(document, window.location.search);
}

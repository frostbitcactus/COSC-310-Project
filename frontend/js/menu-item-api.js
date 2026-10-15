export function menuItemUrl(restaurantId) {
    return `/restaurants/${encodeURIComponent(restaurantId)}/menu`;
}

async function readResponse(response) {
    let data;
    try {
        data = await response.json();
    } catch {
        throw new Error("The server sent an unreadable response. Please try again.");
    }
    if (!response.ok) {
        if (response.status === 404) {
            throw new Error("The restaurant or menu item could not be found.");
        }
        if (response.status === 422) {
            if (Array.isArray(data.detail)) {
                const messages = data.detail.map(error =>
                    `${error.loc.slice(1).join(".")}: ${error.msg}`);
                throw new Error(messages.join("; "));
            }
            throw new Error(data.detail || "Check the item details and try again.");
        }
        throw new Error("The server could not save or load the item. Please try again.");
    }
    return data;
}

export function createMenuApi(request = fetch) {
    return {
        async getRestaurant(restaurantId) {
            return readResponse(await request(`/restaurants/${encodeURIComponent(restaurantId)}`));
        },
        async saveItem(restaurantId, itemId, data) {
            const response = await request(menuItemUrl(restaurantId), {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify(data),
            });
            return readResponse(response);
        },
    };
}

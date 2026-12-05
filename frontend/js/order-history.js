import {addCancelButton} from "./order-actions.js";
const money = new Intl.NumberFormat("en-CA", {style: "currency", currency: "CAD"});

export async function loadOrderHistory(document, request = fetch) {
    const message = document.getElementById("history-message");
    const list = document.getElementById("orders");
    try {
        const response = await request("/orders");
        if (!response.ok) {
            message.textContent = response.status === 401 ? "Sign in to view your orders." : "Could not load orders.";
            return;
        }

        const orders = await response.json();
        if (orders.length === 0) {
            message.textContent = "You have no orders yet.";
            return;
        }

        list.textContent = "";
        for (const order of orders) {
            const row = document.createElement("li");
            const link = document.createElement("a");
            link.href = `./order-confirmation.html?order_id=${encodeURIComponent(order.order_id)}`;
            const date = new Date(order.creation_time).toLocaleDateString();
            link.textContent = `${order.order_id} · ${date} · ${order.order_status} · ${money.format(order.total_price)}`;
            row.append(link);
            addCancelButton(document, row, order, request, updated => {
                link.textContent = `${updated.order_id} · ${date} · ${updated.order_status} · ${money.format(updated.total_price)}`;
            }, message);
            list.append(row);
        }
        list.hidden = false;
        message.textContent = "";
    } catch {
        message.textContent = "Could not load orders.";
    }
}

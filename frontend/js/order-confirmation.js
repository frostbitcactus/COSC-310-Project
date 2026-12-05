import {addCancelButton} from "./order-actions.js";
const money = new Intl.NumberFormat("en-CA", {style: "currency", currency: "CAD"});

export async function loadOrderConfirmation(document, search, request = fetch) {
    const message = document.getElementById("order-message");
    const details = document.getElementById("order-details");
    const orderId = new URLSearchParams(search).get("order_id");

    if (!orderId) {
        message.textContent = "No order was selected.";
        return;
    }

    try {
        const response = await request(`/orders/${encodeURIComponent(orderId)}`);
        if (!response.ok) {
            const errors = {
                401: "Sign in to view your order.",
                403: "You can only view your own orders.",
                404: "Order not found.",
            };
            message.textContent = errors[response.status] ?? "Could not load this order.";
            return;
        }

        const order = await response.json();
        document.getElementById("order-id").textContent = order.order_id;
        document.getElementById("order-time").textContent = new Date(order.creation_time).toLocaleString();
        document.getElementById("order-status").textContent = order.order_status;
        document.getElementById("order-total").textContent = money.format(order.total_price);
        const items = document.getElementById("order-items");
        items.textContent = "";
        for (const item of order.items) {
            const row = document.createElement("li");
            row.textContent = `${item.name} × ${item.quantity} at ${money.format(item.unit_price)} each`;
            items.append(row);
        }
        const actions = document.getElementById("order-actions");
        if (actions) {
            actions.textContent = "";
            addCancelButton(document, actions, order, request, updated => {
                document.getElementById("order-status").textContent = updated.order_status;
            }, message);
        }
        details.hidden = false;
        message.textContent = "";
    } catch {
        message.textContent = "Could not load this order.";
    }
}

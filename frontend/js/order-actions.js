export function addCancelButton(document, parent, order, request, onSaved, message) {
    if (order.order_status !== "placed") return null;
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Cancel order";
    button.addEventListener?.("click", async () => {
        if (button.disabled) return;
        button.disabled = true;
        try {
            const response = await request(`/orders/${encodeURIComponent(order.order_id)}/cancel`, {method: "POST"});
            const data = await response.json();
            if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Could not cancel order.");
            button.hidden = true;
            message.textContent = "Order cancelled.";
            onSaved(data);
        } catch (error) {
            message.textContent = error.message;
            button.disabled = false;
        }
    });
    parent.append(button);
    return button;
}

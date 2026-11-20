const money = new Intl.NumberFormat("en-CA", {style: "currency", currency: "CAD"});

export async function setupCheckout(document, request, navigate) {
    const button = document.getElementById("checkout-button");
    const message = document.getElementById("checkout-message");
    const total = document.getElementById("checkout-total");
    let saving = false;
    let saved = false;
    button.disabled = true;
    message.textContent = "Checking current prices and availability…";

    try {
        const response = await request("/checkout");
        const data = await response.json();
        if (!response.ok) {
            message.textContent = typeof data.detail === "string" ? data.detail : "Your cart cannot be checked out.";
            return;
        }
        total.textContent = money.format(data.total_price);
        message.textContent = "Checkout uses current menu prices. Your total includes tax and delivery.";
        button.disabled = false;
    } catch {
        message.textContent = "Could not load checkout. Please try again.";
        return;
    }

    button.addEventListener("click", async () => {
        if (saving || saved) return;
        saving = true;
        button.disabled = true;
        message.textContent = "Saving your order…";
        try {
            const response = await request("/checkout", {method: "POST"});
            const data = await response.json();
            if (!response.ok) {
                if (data.detail?.order_id) {
                    saved = true;
                    message.textContent = data.detail.message;
                    const link = document.getElementById("saved-order-link");
                    link.href = "./order-confirmation.html?order_id=" + encodeURIComponent(data.detail.order_id);
                    link.hidden = false;
                } else {
                    message.textContent = typeof data.detail === "string" ? data.detail : "Could not place the order.";
                }
                return;
            }
            saved = true;
            navigate("./order-confirmation.html?order_id=" + encodeURIComponent(data.order_id));
        } catch {
            message.textContent = "Could not confirm the order. Check your order history before trying again.";
        } finally {
            saving = false;
            button.disabled = saved;
        }
    });
}

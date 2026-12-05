const nextStatus = {placed: "accepted", accepted: "preparing", confirmed: "preparing", preparing: "ready_for_pickup"};

export async function setupOrderQueue(document, request) {
    const message = document.getElementById("queue-message");
    const list = document.getElementById("queue-orders");
    const reload = document.getElementById("queue-reload");
    let busy = false;
    async function refresh() {
        if (busy) return;
        busy = true;
        reload.disabled = true;
        try {
            const account = await request("/auth/me");
            const user = await account.json();
            if (!account.ok) throw new Error("Sign in as a restaurant manager or admin.");
            if (!["restaurant_manager", "admin"].includes(user.role)) throw new Error("Manager or admin role required.");
            if (user.role === "restaurant_manager" && !user.restaurant_id) throw new Error("No restaurant is assigned to your account.");
            const path = user.role === "admin" ? "/admin/orders" : `/restaurants/${encodeURIComponent(user.restaurant_id)}/orders`;
            const response = await request(path);
            const orders = await response.json();
            if (!response.ok) throw new Error(typeof orders.detail === "string" ? orders.detail : "Could not load orders.");
            list.textContent = "";
            for (const order of orders) {
                const row = document.createElement("li");
                const text = document.createElement("p");
                text.textContent = `${order.order_id} · ${order.customer_id} · ${order.order_status} · $${Number(order.total_price).toFixed(2)}`;
                row.append(text);
                for (const item of order.items) {
                    const detail = document.createElement("p");
                    detail.textContent = `${item.quantity} × ${item.name}`;
                    row.append(detail);
                }
                const actions = [];
                if (nextStatus[order.order_status]) actions.push([`Mark ${nextStatus[order.order_status].replaceAll("_", " ")}`, "status", nextStatus[order.order_status]]);
                if (["placed", "accepted", "confirmed"].includes(order.order_status)) actions.push(["Cancel order", "cancel", null]);
                for (const [label, action, status] of actions) {
                    const button = document.createElement("button");
                    button.type = "button";
                    button.textContent = label;
                    button.addEventListener("click", async () => {
                        if (busy) return;
                        busy = true;
                        button.disabled = true;
                        let succeeded = false;
                        try {
                            const options = action === "cancel" ? {method: "POST"} : {method: "PATCH", body: {order_status: status}};
                            const result = await request(`/orders/${encodeURIComponent(order.order_id)}/${action}`, options);
                            const saved = await result.json();
                            if (!result.ok) throw new Error(typeof saved.detail === "string" ? saved.detail : "Could not update order.");
                            succeeded = true;
                        } catch (error) {
                            message.textContent = error.message;
                        } finally {
                            busy = false;
                            button.disabled = false;
                        }
                        if (succeeded) await refresh();
                    });
                    row.append(button);
                }
                list.append(row);
            }
            message.textContent = orders.length ? "Orders are up to date." : "No orders yet.";
        } catch (error) {
            message.textContent = error.message;
        } finally {
            busy = false;
            reload.disabled = false;
        }
    }
    reload.addEventListener("click", refresh);
    await refresh();
    return refresh;
}

import { getCart } from "./api.js";


export function formatCartMoney(value) {
    return `$${Number(value).toFixed(2)}`;
}


export function renderCart(document, cart) {
    const status = document.getElementById("cart-status");
    const content = document.getElementById("cart-content");
    const list = document.getElementById("cart-items");

    list.textContent = "";
    content.hidden = false;

    if (!cart.items.length) {
        status.textContent = "Your cart is empty.";
    } else {
        status.textContent = "";
        for (const item of cart.items) {
            const line = document.createElement("li");
            line.className = item.available ? "cart-line" : "cart-line unavailable";

            const name = document.createElement("span");
            name.textContent = item.name;

            const quantity = document.createElement("span");
            quantity.textContent = `Qty ${item.quantity}`;

            const price = document.createElement("strong");
            price.textContent = formatCartMoney(item.line_total);

            line.append(name, quantity, price);

            if (!item.available) {
                const unavailable = document.createElement("p");
                unavailable.textContent = "Unavailable";
                line.append(unavailable);
            }

            list.appendChild(line);
        }
    }

    document.getElementById("cart-subtotal").textContent = formatCartMoney(cart.subtotal);
    document.getElementById("cart-tax").textContent = formatCartMoney(cart.tax);
    document.getElementById("cart-delivery").textContent = formatCartMoney(cart.delivery_fee);
    document.getElementById("cart-total").textContent = formatCartMoney(cart.total);
}


export async function loadCart(document = globalThis.document, readCart = getCart) {
    const status = document.getElementById("cart-status");
    status.textContent = "Loading cart...";
    document.getElementById("cart-content").hidden = true;
    try {
        renderCart(document, await readCart());
    } catch (error) {
        status.textContent = error.message;
        console.error(error);
    }
}


if (typeof document !== "undefined") {
    loadCart();
}

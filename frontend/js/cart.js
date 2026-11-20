import {
    clearCart,
    getCart,
    removeCartItem,
    updateCartItem
} from "./api.js";


export function formatCartMoney(value) {
    return `$${Number(value).toFixed(2)}`;
}


export function renderCart(
    document,
    cart,
    actions = { updateCartItem, removeCartItem, clearCart }
) {
    const status = document.getElementById("cart-status");
    const content = document.getElementById("cart-content");
    const list = document.getElementById("cart-items");

    list.textContent = "";
    content.hidden = false;
    const checkoutLink = document.getElementById("checkout-link");
    if (checkoutLink) {
        checkoutLink.hidden = cart.items.length === 0 || cart.items.some(item => !item.available);
    }

    if (!cart.items.length) {
        status.textContent = "Your cart is empty.";
    } else {
        status.textContent = "";
        for (const item of cart.items) {
            const line = document.createElement("li");
            line.className = item.available ? "cart-line" : "cart-line unavailable";

            const name = document.createElement("span");
            name.textContent = item.name;

            const quantityInput = document.createElement("input");
            quantityInput.type = "number";
            quantityInput.min = "0";
            quantityInput.max = "50";
            quantityInput.value = String(item.quantity);
            quantityInput.setAttribute("aria-label", `Quantity for ${item.name}`);

            const updateButton = document.createElement("button");
            updateButton.type = "button";
            updateButton.textContent = "Update";
            updateButton.addEventListener("click", async () => {
                const quantity = Number(quantityInput.value);
                if (quantityInput.value.trim() === "" || !Number.isInteger(quantity) || quantity < 0 || quantity > 50) {
                    status.textContent = "Choose a quantity from 0 to 50.";
                    return;
                }
                await runCartAction(
                    document,
                    status,
                    () => actions.updateCartItem(item.item_id, quantity),
                    actions
                );
            });

            const removeButton = document.createElement("button");
            removeButton.type = "button";
            removeButton.textContent = "Remove";
            removeButton.addEventListener("click", async () => {
                await runCartAction(
                    document,
                    status,
                    () => actions.removeCartItem(item.item_id),
                    actions
                );
            });

            const price = document.createElement("strong");
            price.textContent = formatCartMoney(item.line_total);

            line.append(name, quantityInput, updateButton, removeButton, price);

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
    const clearButton = document.getElementById("clear-cart");
    clearButton.hidden = cart.items.length === 0;
    clearButton.onclick = async () => {
        await runCartAction(
            document,
            status,
            () => actions.clearCart(),
            actions
        );
    };
}


async function runCartAction(document, status, action, actions) {
    try {
        status.textContent = "Updating cart...";
        renderCart(document, await action(), actions);
    } catch (error) {
        status.textContent = error.message;
    }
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

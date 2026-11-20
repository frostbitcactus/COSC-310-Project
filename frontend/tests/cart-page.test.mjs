import test from "node:test";
import assert from "node:assert/strict";
import {renderCart} from "../js/cart.js";

function makeElement() {
    return {
        children: [],
        listeners: {},
        hidden: false,
        textContent: "",
        append(...elements) { this.children.push(...elements); },
        appendChild(element) { this.children.push(element); },
        addEventListener(event, callback) { this.listeners[event] = callback; },
        setAttribute(name, value) { this[name] = value; }
    };
}

function makeDocument() {
    const elements = new Map([
        "cart-status", "cart-content", "cart-items", "cart-subtotal",
        "cart-tax", "cart-delivery", "cart-total", "clear-cart"
    ].map(id => [id, makeElement()]));
    return {
        getElementById: id => elements.get(id),
        createElement: () => makeElement()
    };
}

const sampleCart = {
    items: [{
        item_id: "menu-1",
        name: "Pizza",
        quantity: 2,
        line_total: "30.00",
        available: true
    }],
    subtotal: "30.00",
    tax: "3.60",
    delivery_fee: "3.00",
    total: "36.60"
};

test("quantity update renders the server response", async () => {
    const document = makeDocument();
    const response = {
        ...sampleCart,
        items: [{ ...sampleCart.items[0], quantity: 4 }]
    };
    const calls = [];

    renderCart(document, sampleCart, {
        updateCartItem: async (id, quantity) => {
            calls.push([id, quantity]);
            return response;
        },
        removeCartItem: async () => response,
        clearCart: async () => response
    });

    const line = document.getElementById("cart-items").children[0];
    line.children[1].value = "4";
    await line.children[2].listeners.click();

    assert.deepEqual(calls, [["menu-1", 4]]);
    assert.equal(document.getElementById("cart-items").children[0].children[1].value, "4");
    assert.equal(document.getElementById("cart-total").textContent, "$36.60");
});

test("remove and clear controls render empty response", async () => {
    const document = makeDocument();
    const emptyCart = { ...sampleCart, items: [], subtotal: "0.00", tax: "0.00", delivery_fee: "0.00", total: "0.00" };
    let removeCalls = 0;
    let clearCalls = 0;

    renderCart(document, sampleCart, {
        updateCartItem: async () => emptyCart,
        removeCartItem: async () => { removeCalls++; return emptyCart; },
        clearCart: async () => { clearCalls++; return emptyCart; }
    });
    const line = document.getElementById("cart-items").children[0];
    await line.children[3].listeners.click();
    assert.equal(removeCalls, 1);
    assert.equal(document.getElementById("cart-status").textContent, "Your cart is empty.");

    renderCart(document, sampleCart, {
        updateCartItem: async () => emptyCart,
        removeCartItem: async () => emptyCart,
        clearCart: async () => { clearCalls++; return emptyCart; }
    });
    await document.getElementById("clear-cart").onclick();
    assert.equal(clearCalls, 1);
    assert.equal(document.getElementById("cart-status").textContent, "Your cart is empty.");
});

test("rejected update keeps cart visible and reports error", async () => {
    const document = makeDocument();
    renderCart(document, sampleCart, {
        updateCartItem: async () => { throw new Error("Quantity limit exceeded"); },
        removeCartItem: async () => sampleCart,
        clearCart: async () => sampleCart
    });

    const line = document.getElementById("cart-items").children[0];
    line.children[1].value = "50";
    await line.children[2].listeners.click();
    assert.equal(document.getElementById("cart-status").textContent, "Quantity limit exceeded");
    assert.equal(document.getElementById("cart-items").children.length, 1);
});

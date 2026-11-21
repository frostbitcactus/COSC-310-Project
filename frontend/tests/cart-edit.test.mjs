
import test from "node:test";
import assert from "node:assert/strict";
import {renderCart} from "../js/cart.js";
import {makeDocument, sampleCart} from "./cart-fixtures.mjs";


test("quantity update renders the server response", async () => {
    const document = makeDocument();
    const response = {
        ...sampleCart,
        items: [{...sampleCart.items[0], quantity: 4, line_total: "60.00"}],
        subtotal: "60.00",
        tax: "7.20",
        delivery_fee: "3.00",
        total: "70.20"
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
    assert.equal(document.getElementById("cart-subtotal").textContent, "$60.00");
    assert.equal(document.getElementById("cart-tax").textContent, "$7.20");
    assert.equal(document.getElementById("cart-total").textContent, "$70.20");
});


test("remove and clear controls render empty response", async () => {
    const document = makeDocument();
    const emptyCart = {
        ...sampleCart, items: [], subtotal: "0.00",
        tax: "0.00", delivery_fee: "0.00", total: "0.00"
    };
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
    assert.equal(document.getElementById("clear-cart").hidden, true);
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


test("invalid quantities do not send update requests", async () => {
    const document = makeDocument();
    let calls = 0;

    renderCart(document, sampleCart, {
        updateCartItem: async () => { calls++; return sampleCart; },
        removeCartItem: async () => sampleCart,
        clearCart: async () => sampleCart
    });

    const line = document.getElementById("cart-items").children[0];

    for (const value of ["", "-1", "1.5", "51"]) {
        line.children[1].value = value;
        await line.children[2].listeners.click();
        assert.equal(document.getElementById("cart-status").textContent, "Choose a quantity from 0 to 50.");
    }

    assert.equal(calls, 0);
    assert.equal(document.getElementById("cart-items").children.length, 1);
});

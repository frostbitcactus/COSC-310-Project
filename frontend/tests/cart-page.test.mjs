import test from "node:test";
import assert from "node:assert/strict";
import {renderCart, loadCart} from "../js/cart.js";
import {makeDocument, sampleCart} from "./cart-fixtures.mjs";

test("renderCart displays server totals and unavailable lines", () => {
    const document = makeDocument();
    renderCart(document, {...sampleCart, total: "99.99", items: [{...sampleCart.items[0], available: false}]});
    assert.equal(document.getElementById("cart-total").textContent, "$99.99");
    assert.equal(document.getElementById("cart-subtotal").textContent, "$30.00");
    const line = document.getElementById("cart-items").children[0];
    assert.match(line.className, /unavailable/);
    assert.equal(line.children.at(-1).textContent, "Unavailable");
});

test("loadCart shows loading then renders the API response", async () => {
    const document = makeDocument();
    let resolve;
    const loading = loadCart(document, () => new Promise(done => { resolve = done; }));
    assert.equal(document.getElementById("cart-status").textContent, "Loading cart...");
    assert.equal(document.getElementById("cart-content").hidden, true);
    resolve(sampleCart);
    await loading;
    assert.equal(document.getElementById("cart-total").textContent, "$36.60");
    assert.equal(document.getElementById("cart-content").hidden, false);
});

test("loadCart shows empty, signed-out and server error states", async () => {
    const document = makeDocument();
    await loadCart(document, async () => ({...sampleCart, items: []}));
    assert.equal(document.getElementById("cart-status").textContent, "Your cart is empty.");
    for (const message of ["Sign in as a customer to view your cart.", "Server unavailable"]) {
        await loadCart(document, async () => { throw new Error(message); });
        assert.equal(document.getElementById("cart-status").textContent, message);
        assert.equal(document.getElementById("cart-content").hidden, true);
    }
});

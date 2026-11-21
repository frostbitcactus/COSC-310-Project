import assert from "node:assert/strict";
import test from "node:test";
import {renderCart, loadCart} from "../js/cart.js";
import {makeDocument, makeElement, sampleCart} from "./cart-fixtures.mjs";

function page() {
    const document = makeDocument();
    const checkout = makeElement();
    const lookup = document.getElementById;
    document.getElementById = id => id === "checkout-link" ? checkout : lookup(id);
    return {document, checkout};
}

for (const [name, items, hidden] of [
    ["available items", sampleCart.items, false],
    ["empty cart", [], true],
    ["unavailable item", [{...sampleCart.items[0], available: false}], true],
]) {
    test(`checkout link handles ${name}`, () => {
        const {document, checkout} = page();
        renderCart(document, {...sampleCart, items});
        assert.equal(checkout.hidden, hidden);
    });
}

test("failed cart loading keeps checkout inside hidden content", async () => {
    const {document} = page();
    await loadCart(document, async () => {throw new Error("Not signed in");});
    assert.equal(document.getElementById("cart-content").hidden, true);
    assert.equal(document.getElementById("cart-status").textContent, "Not signed in");
});

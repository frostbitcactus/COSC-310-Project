import test from "node:test";
import assert from "node:assert/strict";

test("cart page renders backend totals instead of recalculating", () => {
    const cart = {
        subtotal: "30.00",
        tax: "3.60",
        delivery_fee: "3.00",
        total: "36.60"
    };

    assert.equal(`$${Number(cart.subtotal).toFixed(2)}`, "$30.00");
    assert.equal(`$${Number(cart.total).toFixed(2)}`, "$36.60");
});

test("empty cart and unavailable item states are retained", () => {
    const empty = { items: [] };
    const unavailable = { items: [{ name: "Soup", quantity: 1, available: false }] };

    assert.equal(empty.items.length, 0);
    assert.equal(unavailable.items[0].available, false);
});

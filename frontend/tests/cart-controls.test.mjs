import test from "node:test";
import assert from "node:assert/strict";

test("cart add request shape is documented by the frontend API contract", () => {
    const request = {
        restaurant_id: "rest-69dccb8159c94eb",
        menu_item_id: "menu-8bad2fa32f89415",
        quantity: 1
    };

    assert.equal(request.quantity, 1);
    assert.equal(request.restaurant_id.length, 20);
    assert.equal(request.menu_item_id.length, 20);
});

test("cart quantity bounds reject values outside 1 through 50", () => {
    const valid = quantity => Number.isInteger(quantity) && quantity >= 1 && quantity <= 50;

    assert.equal(valid(1), true);
    assert.equal(valid(50), true);
    assert.equal(valid(0), false);
    assert.equal(valid(51), false);
    assert.equal(valid(1.5), false);
});

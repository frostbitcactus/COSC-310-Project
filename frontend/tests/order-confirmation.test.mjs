import assert from "node:assert/strict";
import test from "node:test";
import {loadOrderConfirmation} from "../js/order-confirmation.js";

function makePage() {
    const elements = {};
    for (const id of ["order-message", "order-details", "order-id", "order-time", "order-status", "order-total", "order-items"]) {
        elements[id] = {textContent: "", hidden: true, children: [], append(node) { this.children.push(node); }};
    }
    return {elements, getElementById: id => elements[id], createElement: () => ({})};
}

test("shows the saved order and purchase details", async () => {
    const page = makePage();
    const order = {
        order_id: "order-1",
        creation_time: "2026-11-15T18:00:00Z",
        order_status: "placed",
        total_price: 26.50,
        items: [{name: "Cheese Pizza", quantity: 2, unit_price: 12}],
    };
    await loadOrderConfirmation(page, "?order_id=order-1", async url => {
        assert.equal(url, "/orders/order-1");
        return {ok: true, json: async () => order};
    });

    assert.equal(page.elements["order-details"].hidden, false);
    assert.equal(page.elements["order-id"].textContent, "order-1");
    assert.equal(page.elements["order-time"].textContent, new Date(order.creation_time).toLocaleString());
    assert.equal(page.elements["order-status"].textContent, "placed");
    assert.match(page.elements["order-total"].textContent, /26\.50/);
    assert.match(page.elements["order-items"].children[0].textContent, /Cheese Pizza × 2 at .*12\.00 each/);
});

for (const [status, message] of [[404, "Order not found."], [403, "You can only view your own orders."]]) {
    test(`shows an error and hides order details for ${status}`, async () => {
        const page = makePage();
        await loadOrderConfirmation(page, "?order_id=order-1", async () => ({ok: false, status}));
        assert.equal(page.elements["order-message"].textContent, message);
        assert.equal(page.elements["order-details"].hidden, true);
    });
}

import assert from "node:assert/strict";
import test from "node:test";
import {loadOrderHistory} from "../js/order-history.js";

function makePage() {
    function element() {
        return {textContent: "", hidden: true, children: [], append(node) { this.children.push(node); }};
    }
    const elements = {"history-message": element(), orders: element()};
    elements["history-message"].textContent = "Loading orders…";
    return {elements, getElementById: id => elements[id], createElement: element};
}

test("shows loading, then links to each saved order", async () => {
    const page = makePage();
    const orders = [
        {order_id: "order-1", creation_time: "2026-11-15T18:00:00Z", order_status: "placed", total_price: 26.50},
        {order_id: "order-2", creation_time: "2026-11-14T18:00:00Z", order_status: "delivered", total_price: 18},
    ];

    const loading = loadOrderHistory(page, async url => {
        assert.equal(url, "/orders");
        return {ok: true, json: async () => orders};
    });
    assert.equal(page.elements["history-message"].textContent, "Loading orders…");
    await loading;

    assert.equal(page.elements.orders.hidden, false);
    const links = page.elements.orders.children.map(row => row.children[0]);
    assert.deepEqual(links.map(link => link.href), [
        "./order-confirmation.html?order_id=order-1",
        "./order-confirmation.html?order_id=order-2",
    ]);
    assert.match(links[0].textContent, /placed.*26\.50/);
});

test("shows an empty history", async () => {
    const page = makePage();
    await loadOrderHistory(page, async () => ({ok: true, json: async () => []}));
    assert.equal(page.elements["history-message"].textContent, "You have no orders yet.");
    assert.equal(page.elements.orders.hidden, true);
});

test("shows a sign-in message for a rejected login", async () => {
    const page = makePage();
    await loadOrderHistory(page, async () => ({ok: false, status: 401}));
    assert.equal(page.elements["history-message"].textContent, "Sign in to view your orders.");
    assert.equal(page.elements.orders.hidden, true);
});

test("shows an error for a failed request", async () => {
    const page = makePage();
    await loadOrderHistory(page, async () => { throw new Error("Network error"); });
    assert.equal(page.elements["history-message"].textContent, "Could not load orders.");
});

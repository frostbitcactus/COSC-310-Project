import assert from "node:assert/strict";
import test from "node:test";
import {loadReports} from "../js/reports.js";

function makePage() {
    function element() {
        return {textContent: "", hidden: true, children: [], append(node) { this.children.push(node); }};
    }
    const ids = ["reports-message", "reports", "revenue-rows", "top-item-rows", "status-rows"];
    const elements = Object.fromEntries(ids.map(id => [id, element()]));
    elements["reports-message"].textContent = "Loading reports…";
    return {elements, getElementById: id => elements[id], createElement: element};
}

const cellText = table => table.children.map(row => row.children.map(cell => cell.textContent));

function respondWith(data) {
    return async url => ({ok: true, json: async () => data[url]});
}

test("shows all three reports", async () => {
    const page = makePage();
    await loadReports(page, respondWith({
        "/reports/revenue-by-restaurant": [{restaurant_id: "rest-1", restaurant_name: "Pizza Place", revenue: 30.3}],
        "/reports/top-menu-items": [{item_id: "menu-1", name: "Ramen", quantity: 4}],
        "/reports/order-counts": [{status: "delivered", count: 3}],
    }));

    assert.equal(page.elements.reports.hidden, false);
    assert.equal(page.elements["reports-message"].textContent, "");
    assert.equal(cellText(page.elements["revenue-rows"])[0][0], "Pizza Place");
    assert.match(cellText(page.elements["revenue-rows"])[0][1], /30\.30/);
    assert.deepEqual(cellText(page.elements["top-item-rows"]), [["Ramen", "4"]]);
    assert.deepEqual(cellText(page.elements["status-rows"]), [["delivered", "3"]]);
});

test("falls back to the restaurant ID when an order has no saved name", async () => {
    const page = makePage();
    await loadReports(page, respondWith({
        "/reports/revenue-by-restaurant": [{restaurant_id: "rest-1", restaurant_name: null, revenue: 12}],
        "/reports/top-menu-items": [],
        "/reports/order-counts": [],
    }));

    assert.equal(cellText(page.elements["revenue-rows"])[0][0], "rest-1");
});

test("shows empty states when there are no orders", async () => {
    const page = makePage();
    await loadReports(page, respondWith({
        "/reports/revenue-by-restaurant": [],
        "/reports/top-menu-items": [],
        "/reports/order-counts": [],
    }));

    assert.deepEqual(cellText(page.elements["revenue-rows"]), [["No delivered orders yet."]]);
    assert.deepEqual(cellText(page.elements["top-item-rows"]), [["No orders yet."]]);
    assert.deepEqual(cellText(page.elements["status-rows"]), [["No orders yet."]]);
});

test("tells non-admins they cannot view reports", async () => {
    const page = makePage();
    await loadReports(page, async () => ({ok: false, status: 403}));

    assert.equal(page.elements["reports-message"].textContent, "Only admins can view reports.");
    assert.equal(page.elements.reports.hidden, true);
});

test("asks signed-out visitors to sign in", async () => {
    const page = makePage();
    await loadReports(page, async () => ({ok: false, status: 401}));

    assert.equal(page.elements["reports-message"].textContent, "Sign in as an admin to view reports.");
});

test("shows an error when a request fails", async () => {
    const page = makePage();
    await loadReports(page, async () => { throw new Error("Network error"); });

    assert.equal(page.elements["reports-message"].textContent, "Could not load reports.");
    assert.equal(page.elements.reports.hidden, true);
});

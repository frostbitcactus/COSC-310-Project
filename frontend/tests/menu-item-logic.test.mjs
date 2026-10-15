import test from "node:test";
import assert from "node:assert/strict";
import {readItemValues, changedFields} from "../js/menu-item-values.js";
import {createMenuApi, menuItemUrl} from "../js/menu-item-api.js";

const input = {name: "  Pepperoni Pizza  ", menu_category: "Pizza", original_price: "4.236",
    description: "Cheese", discount_fraction: "0", picture_path: "images/pizza.png", available: false};

test("form converts numbers and keeps spaces inside names", () => {
    const item = readItemValues(input);
    assert.equal(item.name, "Pepperoni Pizza");
    assert.equal(item.original_price, 4.236);
    assert.equal(item.discount_fraction, 0);
    assert.equal(item.available, false);
    assert.equal("id" in item, false);
    assert.equal("restaurant_id" in item, false);
});

for (const [field, value] of [["name", " "], ["menu_category", ""], ["picture_path", " "],
    ["original_price", ""], ["original_price", "-1"], ["original_price", "Infinity"],
    ["discount_fraction", ""], ["discount_fraction", "-0.1"], ["discount_fraction", "1.1"]]) {
    test(`form rejects invalid ${field}: ${value}`, () => {
        assert.throws(() => readItemValues({...input, [field]: value}));
    });
}

test("update contains only changed fields, including false and zero", () => {
    const original = {...readItemValues(input), available: true, original_price: 10};
    assert.deepEqual(changedFields({...original, available: false, original_price: 0}, original),
        {available: false, original_price: 0});
    assert.deepEqual(changedFields(original, original), {});
});

test("URLs keep both IDs and encode special characters", () => {
    assert.equal(menuItemUrl("r/a", "i b"), "/restaurants/r%2Fa/menu/i%20b");
});

for (const [itemId, method] of [[null, "POST"], ["item-1", "PATCH"]]) {
    test(`save sends ${method} to the correct URL`, async () => {
        const api = createMenuApi(async (url, options) => {
            assert.equal(url, menuItemUrl("restaurant-1", itemId));
            assert.equal(options.method, method);
            assert.equal(options.headers["Content-Type"], "application/json");
            assert.deepEqual(JSON.parse(options.body), {available: false});
            return new Response(JSON.stringify({id: "item-1"}), {status: itemId ? 200 : 201});
        });
        assert.deepEqual(await api.saveItem("restaurant-1", itemId, {available: false}), {id: "item-1"});
    });
}

test("edit loads the agreed detail endpoint", async () => {
    const api = createMenuApi(async url => {
        assert.equal(url, "/restaurants/restaurant-1/menu/item-1");
        return new Response(JSON.stringify({id: "item-1"}));
    });
    assert.deepEqual(await api.getItem("restaurant-1", "item-1"), {id: "item-1"});
});

for (const [status, detail, message] of [
    [404, "Missing", /could not be found/],
    [422, [{loc: ["body", "name"], msg: "Must not be blank"}], /name: Must not be blank/],
    [422, "Category is invalid", /Category is invalid/],
    [500, "Server error", /Please try again/],
]) {
    test(`API reports ${status} errors clearly`, async () => {
        const api = createMenuApi(async () => new Response(JSON.stringify({detail}), {status}));
        await assert.rejects(api.saveItem("r", null, {}), message);
    });
}

test("unreadable server response produces a useful error", async () => {
    const api = createMenuApi(async () => new Response("not json"));
    await assert.rejects(api.getItem("r", "i"), /unreadable response/);
});

test("network errors propagate so the form can show failure", async () => {
    const api = createMenuApi(async () => {throw new Error("Network unavailable");});
    await assert.rejects(api.saveItem("r", null, {}), /Network unavailable/);
});

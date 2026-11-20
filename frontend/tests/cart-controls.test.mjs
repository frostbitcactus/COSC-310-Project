import test, {afterEach} from "node:test";
import assert from "node:assert/strict";

globalThis.window = {location: {search: "?restaurant_id=rest-1"}};
const storage = new Map();
globalThis.localStorage = {
    getItem: key => storage.get(key) ?? null,
    setItem: (key, value) => storage.set(key, value),
    removeItem: key => storage.delete(key)
};
const api = await import("../js/api.js");
const {createMenuItem} = await import("../js/menu.js");
const {setupItemCartControl} = await import("../js/menu-item.js");

function element() {
    return {
        children: [], listeners: {}, value: "1", disabled: false, textContent: "",
        append(...items) { this.children.push(...items); },
        appendChild(item) { this.children.push(item); },
        addEventListener(event, callback) { this.listeners[event] = callback; }
    };
}

function documentForControls() {
    const elements = new Map(["add-to-cart", "item-quantity", "cart-status"].map(id => [id, element()]));
    return {getElementById: id => elements.get(id), createElement: element};
}

function signIn(role = "customer") {
    storage.set("pakd.session", JSON.stringify({
        access_token: "test-token", expires_at: Date.now() + 60000,
        user: {email: "customer@example.com", role}
    }));
}

const item = {id: "menu-1", name: "Pizza", available: true, discounted_price: 9};

afterEach(() => {
    storage.clear();
    delete globalThis.document;
});

test("actual add helper sends bearer authentication and the agreed body", async () => {
    signIn();
    let sent;
    globalThis.fetch = async (url, options) => {
        sent = {url, ...options};
        return Response.json({cart_id: "cart-1", items: []}, {status: 201});
    };
    const result = await api.addCartItem("rest-1", "menu-1", 3);
    assert.equal(sent.url, "/cart/items");
    assert.equal(sent.headers.Authorization, "Bearer test-token");
    assert.equal(sent.headers["X-Customer-Email"], undefined);
    assert.deepEqual(JSON.parse(sent.body), {restaurant_id: "rest-1", menu_item_id: "menu-1", quantity: 3});
    assert.equal(result.cart_id, "cart-1");
});

test("signed-out and manager sessions cannot add but public browsing works", async () => {
    let requests = 0;
    globalThis.fetch = async () => { requests++; return Response.json([item]); };
    await assert.rejects(api.addCartItem("rest-1", "menu-1"), /Sign in as a customer/);
    signIn("restaurant_manager");
    await assert.rejects(api.addCartItem("rest-1", "menu-1"), /Sign in as a customer/);
    storage.clear();
    assert.deepEqual(await api.getMenu("rest-1"), [item]);
    assert.equal(requests, 1);
});

test("detail controls reject invalid quantity without sending a request", async () => {
    signIn();
    globalThis.document = documentForControls();
    let requests = 0;
    globalThis.fetch = async () => { requests++; return Response.json({}); };
    setupItemCartControl(item);
    document.getElementById("item-quantity").value = "1.5";
    await document.getElementById("add-to-cart").listeners.click();
    assert.equal(requests, 0);
    assert.equal(document.getElementById("cart-status").textContent, "Choose a quantity from 1 to 50.");
});

test("detail controls show unavailable and signed-out states", () => {
    globalThis.document = documentForControls();
    setupItemCartControl({...item, available: false});
    assert.equal(document.getElementById("add-to-cart").disabled, true);
    assert.match(document.getElementById("cart-status").textContent, /unavailable/);
    globalThis.document = documentForControls();
    setupItemCartControl(item);
    assert.equal(document.getElementById("add-to-cart").disabled, true);
    assert.match(document.getElementById("cart-status").textContent, /Sign in/);
});

test("detail controls send quantity and display mixed-restaurant errors", async () => {
    signIn();
    globalThis.document = documentForControls();
    let sent;
    globalThis.fetch = async (url, options) => {
        sent = JSON.parse(options.body);
        return Response.json({detail: "Cannot add items from another restaurant"}, {status: 422});
    };
    setupItemCartControl(item);
    document.getElementById("item-quantity").value = "4";
    await document.getElementById("add-to-cart").listeners.click();
    assert.deepEqual(sent, {restaurant_id: "rest-1", menu_item_id: "menu-1", quantity: 4});
    assert.match(document.getElementById("cart-status").textContent, /another restaurant/);
    assert.equal(document.getElementById("add-to-cart").disabled, false);
});

test("menu button supports repeated adds and reports network errors", async () => {
    signIn();
    globalThis.document = documentForControls();
    let requests = 0;
    globalThis.fetch = async () => { requests++; return Response.json({cart_id: "cart-1"}); };
    const row = createMenuItem(item, "rest-1");
    const button = row.children[1];
    await button.listeners.click();
    await button.listeners.click();
    assert.equal(requests, 2);
    assert.equal(button.disabled, false);
    globalThis.fetch = async () => { throw new Error("Network unavailable"); };
    await button.listeners.click();
    assert.equal(button.textContent, "Network unavailable");
    assert.equal(button.disabled, false);
});

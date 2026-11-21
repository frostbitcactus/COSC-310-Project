import test from "node:test";
import assert from "node:assert/strict";
import {setupMenuManager} from "../js/menu-manager.js";

function makeDocument() {
    const controls = {};
    for (const id of ["manager-restaurant", "manager-item", "add-menu-item", "edit-menu-item",
        "manager-status", "reload-restaurants"]) {
        controls[id] = {
            value: "", hidden: true, disabled: false, textContent: "", options: [], listeners: {},
            addEventListener(name, handler) {this.listeners[name] = handler;},
            replaceChildren(...options) {this.options = options;},
            append(option) {this.options.push(option);},
            removeAttribute(name) {delete this[name];},
        };
    }
    return {getElementById: id => controls[id], createElement: () => ({})};
}

const restaurants = [{id: "r&1", name: "Pizza Place"}, {id: "r2", name: "Cafe"}];
const item = {id: "i/1", restaurant_id: "r&1", name: "Pizza"};
const response = data => ({ok: true, json: async () => data});
const control = (document, id) => document.getElementById(id);

function server({restaurantId = "r&1", menu = [item]} = {}) {
    const urls = [];
    const request = async url => {
        urls.push(url);
        if (url === "/auth/me") return response({role: "restaurant_manager", restaurant_id: restaurantId});
        if (url === "/restaurants") return response(restaurants);
        return response(menu);
    };
    return {urls, request};
}

test("manager sees only their own restaurant and builds add/edit links for it", async () => {
    const document = makeDocument();
    const {urls, request} = server();
    await setupMenuManager(document, request);
    assert.deepEqual(urls, ["/auth/me", "/restaurants", "/restaurants/r%261/menu"]);
    assert.deepEqual(control(document, "manager-restaurant").options.map(option => option.value), ["", "r&1"]);
    assert.equal(control(document, "manager-restaurant").value, "r&1");
    const add = new URL(control(document, "add-menu-item").href, "http://localhost/app/");
    assert.equal(add.pathname, "/app/menu-item-form.html");
    assert.equal(add.searchParams.get("restaurant_id"), "r&1");
    assert.equal(add.searchParams.has("item_id"), false);
    assert.equal(control(document, "add-menu-item").hidden, false);
    control(document, "manager-item").value = item.id;
    control(document, "manager-item").listeners.change();
    const edit = new URL(control(document, "edit-menu-item").href, "http://localhost/app/");
    assert.equal(edit.searchParams.get("restaurant_id"), "r&1");
    assert.equal(edit.searchParams.get("item_id"), item.id);
    assert.equal(control(document, "edit-menu-item").hidden, false);
});

test("empty menu allows creation and keeps editing unavailable", async () => {
    const document = makeDocument();
    await setupMenuManager(document, server({restaurantId: "r2", menu: []}).request);
    assert.equal(control(document, "add-menu-item").hidden, false);
    assert.equal(control(document, "manager-item").disabled, true);
    assert.equal(control(document, "edit-menu-item").hidden, true);
    assert.match(control(document, "manager-status").textContent, /no menu items/);
});

test("items from another restaurant are not offered for editing", async () => {
    const document = makeDocument();
    await setupMenuManager(document, server({restaurantId: "r2"}).request);
    assert.equal(control(document, "manager-item").disabled, true);
    assert.equal(control(document, "edit-menu-item").hidden, true);
});

test("a manager without a restaurant is told to create one and cannot add items", async () => {
    const document = makeDocument();
    const {urls, request} = server({restaurantId: null});
    await setupMenuManager(document, request);
    assert.deepEqual(urls, ["/auth/me"]);
    assert.match(control(document, "manager-status").textContent, /do not manage a restaurant/);
    assert.equal(control(document, "manager-restaurant").disabled, true);
    assert.equal(control(document, "add-menu-item").hidden, true);
});

test("failed restaurant load shows feedback and can be retried", async () => {
    const document = makeDocument();
    const {request} = server();
    let calls = 0;
    await setupMenuManager(document, async url => {
        if (++calls === 1) throw new Error("Network unavailable");
        return request(url);
    });
    assert.match(control(document, "manager-status").textContent, /Network unavailable/);
    assert.equal(control(document, "manager-restaurant").disabled, true);
    assert.equal(control(document, "reload-restaurants").disabled, false);
    await control(document, "reload-restaurants").listeners.click();
    assert.equal(control(document, "manager-restaurant").disabled, false);
});

test("a failed menu request keeps editing unavailable", async () => {
    const document = makeDocument();
    const {request} = server();
    await setupMenuManager(document, async url => url.endsWith("/menu") ? {ok: false} : request(url));
    assert.match(control(document, "manager-status").textContent, /Unable to load menu items/);
    assert.equal(control(document, "edit-menu-item").hidden, true);
});

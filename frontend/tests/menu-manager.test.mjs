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

async function chooseRestaurant(document, id) {
    control(document, "manager-restaurant").value = id;
    await control(document, "manager-restaurant").listeners.change();
}

test("manager builds add/edit links from the selected restaurant and item", async () => {
    const document = makeDocument();
    const urls = [];
    await setupMenuManager(document, async url => {
        urls.push(url);
        return response(url === "/restaurants" ? restaurants : [item]);
    });
    assert.equal(control(document, "add-menu-item").hidden, true);
    await chooseRestaurant(document, "r&1");
    assert.deepEqual(urls, ["/restaurants", "/restaurants/r%261/menu"]);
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
    await setupMenuManager(document, async url => response(url === "/restaurants" ? restaurants : []));
    await chooseRestaurant(document, "r2");
    assert.equal(control(document, "add-menu-item").hidden, false);
    assert.equal(control(document, "manager-item").disabled, true);
    assert.equal(control(document, "edit-menu-item").hidden, true);
    assert.match(control(document, "manager-status").textContent, /no menu items/);
});

test("changing restaurants clears the previous edit link and ignores foreign items", async () => {
    const document = makeDocument();
    await setupMenuManager(document, async url => response(url === "/restaurants" ? restaurants : [item]));
    await chooseRestaurant(document, "r&1");
    control(document, "manager-item").value = item.id;
    control(document, "manager-item").listeners.change();
    await chooseRestaurant(document, "r2");
    assert.equal(control(document, "edit-menu-item").hidden, true);
    assert.equal(control(document, "edit-menu-item").href, undefined);
    assert.equal(control(document, "manager-item").disabled, true);
});

test("an older menu response cannot replace the newly selected restaurant's items", async () => {
    const document = makeDocument();
    let finishOld;
    await setupMenuManager(document, url => {
        if (url === "/restaurants") return Promise.resolve(response(restaurants));
        if (url.includes("r%261")) return new Promise(resolve => {finishOld = resolve;});
        return Promise.resolve(response([{id: "new", restaurant_id: "r2", name: "Coffee"}]));
    });
    const oldRequest = chooseRestaurant(document, "r&1");
    await chooseRestaurant(document, "r2");
    finishOld(response([item]));
    await oldRequest;
    assert.deepEqual(control(document, "manager-item").options.map(option => option.value), ["", "new"]);
});

test("failed restaurant load shows feedback and can be retried", async () => {
    const document = makeDocument();
    let calls = 0;
    await setupMenuManager(document, async () => {
        if (++calls === 1) throw new Error("Network unavailable");
        return response(restaurants);
    });
    assert.match(control(document, "manager-status").textContent, /Network unavailable/);
    assert.equal(control(document, "manager-restaurant").disabled, true);
    assert.equal(control(document, "reload-restaurants").disabled, false);
    await control(document, "reload-restaurants").listeners.click();
    assert.equal(control(document, "manager-restaurant").disabled, false);
});

test("empty restaurant list and failed menu requests keep editing unavailable", async () => {
    const empty = makeDocument();
    await setupMenuManager(empty, async () => response([]));
    assert.match(control(empty, "manager-status").textContent, /No restaurants/);
    assert.equal(control(empty, "add-menu-item").hidden, true);
    const document = makeDocument();
    await setupMenuManager(document, async url => url === "/restaurants"
        ? response(restaurants) : {ok: false});
    await chooseRestaurant(document, "r2");
    assert.match(control(document, "manager-status").textContent, /Unable to load menu items/);
    assert.equal(control(document, "edit-menu-item").hidden, true);
});

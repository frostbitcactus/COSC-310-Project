import test from "node:test";
import assert from "node:assert/strict";
import {setupMenuItemForm} from "../js/menu-item-form.js";

const restaurant = {id: "restaurant-1", name: "Pizza Place", menu_categories: ["Pizza", "Sides"]};
const item = {id: "item-1", restaurant_id: "restaurant-1", name: "Cheese Pizza",
    menu_category: "Pizza", original_price: 12.5, description: "Cheese and tomato",
    discount_fraction: 0, picture_path: "images/pizza.png", available: true};

// A small stand-in for the form controls. The tests call the real form handler.
function makeDocument() {
    const elements = {};
    for (const id of ["menu-item-form", "form-fields", "form-status", "save-item", "menu-category",
        "item-name", "original-price", "item-description", "discount-fraction", "picture-path",
        "available", "restaurant-name", "form-title", "back-to-restaurant", "next-item"]) {
        elements[id] = {value: "", checked: false, textContent: "", hidden: true, disabled: false,
            dataset: {}, listeners: {},
            addEventListener(name, callback) {this.listeners[name] = callback;},
            append(option) {if (!this.value) this.value = option.value;},
        };
    }
    elements["form-fields"].disabled = true;
    elements["discount-fraction"].value = "0";
    elements["picture-path"].value = "images/placeholder.png";
    elements.available.checked = true;
    return {getElementById: id => elements[id], createElement: () => ({})};
}

function mockApi(overrides = {}) {
    return {getRestaurant: async () => restaurant, getItem: async () => ({...item}),
        saveItem: async (restaurantId, itemId, changes) => ({...item, ...changes}), ...overrides};
}

function fillCreate(document) {
    document.getElementById("item-name").value = "New Pizza";
    document.getElementById("original-price").value = "8";
}

function submit(document) {
    return document.getElementById("menu-item-form").listeners.submit({preventDefault() {}});
}

test("missing restaurant ID prevents requests and keeps form disabled", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "", mockApi({getRestaurant: () => assert.fail("Should not request")}));
    assert.equal(document.getElementById("form-fields").disabled, true);
    assert.match(document.getElementById("form-status").textContent, /restaurant ID/);
});

test("unknown restaurant displays an error and cannot be submitted", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=missing", mockApi({
        getRestaurant: async () => {throw new Error("Restaurant not found");},
    }));
    assert.match(document.getElementById("form-status").textContent, /not found/);
    assert.equal(document.getElementById("form-fields").disabled, true);
});

test("add form submits correct fields and offers another item after success", async () => {
    const document = makeDocument();
    let calls = 0;
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1", mockApi({
        saveItem: async (restaurantId, itemId, values) => {
            calls++;
            assert.equal(restaurantId, "restaurant-1");
            assert.equal(itemId, null);
            assert.equal(values.name, "New Pizza");
            assert.equal(values.available, true);
            assert.equal("id" in values, false);
            return {...item, ...values};
        },
    }));
    fillCreate(document);
    await submit(document);
    await submit(document);
    assert.equal(calls, 1);
    assert.equal(document.getElementById("form-status").textContent, "Menu item added.");
    assert.equal(document.getElementById("next-item").hidden, false);
    assert.equal(document.getElementById("form-fields").disabled, true);
});

test("duplicate pending submission is ignored", async () => {
    const document = makeDocument();
    let finish;
    let calls = 0;
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1", mockApi({
        saveItem: () => {calls++; return new Promise(resolve => {finish = resolve;});},
    }));
    fillCreate(document);
    const pending = submit(document);
    assert.equal(document.getElementById("form-fields").disabled, true);
    await submit(document);
    assert.equal(calls, 1);
    finish(item);
    await pending;
});

test("save failure keeps input and allows retry", async () => {
    const document = makeDocument();
    let calls = 0;
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1", mockApi({
        saveItem: async () => {
            if (++calls === 1) throw new Error("Network unavailable");
            return item;
        },
    }));
    fillCreate(document);
    await submit(document);
    assert.match(document.getElementById("form-status").textContent, /Network unavailable/);
    assert.equal(document.getElementById("item-name").value, "New Pizza");
    assert.equal(document.getElementById("form-fields").disabled, false);
    await submit(document);
    assert.equal(calls, 2);
});

test("blank name gives validation feedback without submitting", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1", mockApi({
        saveItem: () => assert.fail("Invalid form must not save"),
    }));
    fillCreate(document);
    document.getElementById("item-name").value = "   ";
    await submit(document);
    assert.match(document.getElementById("form-status").textContent, /Enter a name/);
});

test("edit loads existing values and sends only changed price and availability", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1&item_id=item-1", mockApi({
        saveItem: async (restaurantId, itemId, changes) => {
            assert.equal(restaurantId, "restaurant-1");
            assert.equal(itemId, "item-1");
            assert.deepEqual(changes, {original_price: 0, available: false});
            return {...item, ...changes};
        },
    }));
    assert.equal(document.getElementById("item-name").value, "Cheese Pizza");
    document.getElementById("original-price").value = "0";
    document.getElementById("available").checked = false;
    await submit(document);
    assert.equal(document.getElementById("form-status").textContent, "Changes saved.");
});

test("unchanged edit avoids an unnecessary request", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1&item_id=item-1", mockApi({
        saveItem: () => assert.fail("No changes to save"),
    }));
    await submit(document);
    assert.equal(document.getElementById("form-status").textContent, "No changes to save.");
});

test("wrong-restaurant detail response keeps edit form disabled", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1&item_id=item-1", mockApi({
        getItem: async () => ({...item, restaurant_id: "restaurant-2"}),
    }));
    assert.equal(document.getElementById("form-fields").disabled, true);
    assert.match(document.getElementById("form-status").textContent, /does not belong/);
});

test("missing menu item shows load error", async () => {
    const document = makeDocument();
    await setupMenuItemForm(document, "?restaurant_id=restaurant-1&item_id=missing", mockApi({
        getItem: async () => {throw new Error("Menu item not found");},
    }));
    assert.equal(document.getElementById("form-fields").disabled, true);
    assert.match(document.getElementById("form-status").textContent, /not found/);
});

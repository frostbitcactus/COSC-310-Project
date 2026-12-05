import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {renderNavigation} from "../js/navigation.js";

function page(pathname = "/app/order-history.html") {
    const makeElement = tag => ({tag, children: [], attributes: {}, listeners: {},
        setAttribute(key, value) { this.attributes[key] = value; },
        append(child) { this.children.push(child); },
        replaceChildren(...children) { this.children = children; },
        addEventListener(name, listener) { this.listeners[name] = listener; },
    });
    const host = makeElement("div");
    return {host, location: {pathname}, createElement: makeElement,
        getElementById: id => id === "app-navigation" ? host : null};
}
function descendants(element) { return [element, ...element.children.flatMap(descendants)]; }
function links(document) { return descendants(document.host).filter(child => child.tag === "a"); }

test("signed-out navigation offers menu/login without protected role links", () => {
    const doc = page();
    renderNavigation(doc, null);
    assert.deepEqual(links(doc).map(link => link.textContent), ["🍽 PAKD Lunch", "Menu", "Sign in"]);
});
test("customer can reach cart, history and profile without manager links", () => {
    const doc = page();
    renderNavigation(doc, {role: "customer", full_name: "Customer"});
    assert.deepEqual(links(doc).map(link => link.href), ["./index.html", "./index.html", "./cart.html", "./order-history.html", "./customer-profile.html"]);
    assert.equal(links(doc).find(link => link.href === "./order-history.html").attributes["aria-current"], "page");
});
test("manager and admin can navigate queue, delivery and restaurant management", () => {
    for (const role of ["restaurant_manager", "admin"]) {
        const doc = page("/app/order-queue.html");
        renderNavigation(doc, {role, full_name: "Manager"});
        const destinations = links(doc).map(link => link.href);
        for (const target of ["./restaurant_manager_interface.html", "./order-queue.html", "./delivery-management.html", "./create_restaurant_form.html", "./update_restaurant_form.html"]) assert.ok(destinations.includes(target));
        assert.ok(!destinations.includes("./cart.html"));
    }
});
test("sign out uses the shared session logout and user text stays plain text", () => {
    const doc = page();
    let signedOut = 0;
    renderNavigation(doc, {role: "customer", full_name: "<img onerror=alert(1)>"}, () => signedOut++);
    const children = descendants(doc.host);
    assert.equal(children.find(child => child.tag === "span" && child.id !== "account-nav").textContent, "<img onerror=alert(1)>");
    children.find(child => child.tag === "button").listeners.click();
    assert.equal(signedOut, 1);
});
test("workflow pages mount one shared navigation module and retain their page logic", () => {
    for (const name of ["index", "restaurant", "menu", "menu-item", "cart", "checkout", "order-confirmation", "order-history", "order-queue", "restaurant_manager_interface", "create_restaurant_form", "update_restaurant_form", "menu-item-form"]) {
        const html = readFileSync(new URL(`../${name}.html`, import.meta.url), "utf8");
        assert.equal((html.match(/id="app-navigation"/g) || []).length, 1, name);
        assert.equal((html.match(/src=".\/js\/navigation.js"/g) || []).length, 1, name);
    }
});

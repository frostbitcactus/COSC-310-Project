import assert from "node:assert/strict";
import test from "node:test";
import {setupCheckout} from "../js/checkout.js";

function page() {
    const controls = {};
    for (const id of ["checkout-button", "checkout-message", "checkout-total", "saved-order-link"]) {
        controls[id] = {disabled: false, hidden: true, textContent: "", listeners: {},
            addEventListener(name, callback) {this.listeners[name] = callback;}};
    }
    return {controls, getElementById: id => controls[id]};
}

function response(status, body) {
    return {ok: status < 400, status, json: async () => body};
}

test("previews current total, disables saving button, and redirects on success", async () => {
    const doc = page();
    let finish;
    let redirect;
    let posts = 0;
    await setupCheckout(doc, async (url, options) => {
        assert.equal(url, "/checkout");
        if (!options) return response(200, {total_price: "32.00"});
        assert.deepEqual(options, {method: "POST"});
        posts++;
        return new Promise(resolve => {finish = resolve;});
    }, url => {redirect = url;});
    assert.match(doc.controls["checkout-total"].textContent, /32\.00/);
    const click = doc.controls["checkout-button"].listeners.click;
    const pending = click();
    assert.equal(doc.controls["checkout-button"].disabled, true);
    await click();
    assert.equal(posts, 1);
    finish(response(201, {order_id: "order-1"}));
    await pending;
    assert.equal(redirect, "./order-confirmation.html?order_id=order-1");
    assert.equal(doc.controls["checkout-button"].disabled, true);
});

for (const [status, detail] of [
    [400, "Cart is empty"], [401, "Not authenticated"], [404, "Menu item not found"],
    [503, "Order could not be saved. Your cart was kept."],
]) {
    test(`checkout failure ${status} stays on the page with feedback`, async () => {
        const doc = page();
        await setupCheckout(doc, async (url, options) => options
            ? response(status, {detail}) : response(200, {total_price: "32.00"}),
        () => assert.fail("Should not redirect"));
        await doc.controls["checkout-button"].listeners.click();
        assert.equal(doc.controls["checkout-message"].textContent, detail);
        assert.equal(doc.controls["checkout-button"].disabled, false);
    });
}

test("saved order with a cart-close failure offers the receipt and prevents another submit", async () => {
    const doc = page();
    await setupCheckout(doc, async (url, options) => options
        ? response(503, {detail: {order_id: "order-1", message: "Cart could not be closed"}})
        : response(200, {total_price: "32.00"}), () => assert.fail());
    await doc.controls["checkout-button"].listeners.click();
    assert.equal(doc.controls["saved-order-link"].hidden, false);
    assert.equal(doc.controls["saved-order-link"].href, "./order-confirmation.html?order_id=order-1");
    assert.equal(doc.controls["checkout-button"].disabled, true);
});

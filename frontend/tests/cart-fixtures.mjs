export function makeElement() {
    return {
        children: [], listeners: {}, hidden: false, _text: "",
        get textContent() { return this._text; },
        set textContent(value) { this._text = value; this.children = []; },
        append(...elements) { this.children.push(...elements); },
        appendChild(element) { this.children.push(element); },
        addEventListener(event, callback) { this.listeners[event] = callback; },
        setAttribute(name, value) { this[name] = value; }
    };
}

export function makeDocument() {
    const elements = new Map([
        "cart-status", "cart-content", "cart-items", "cart-subtotal",
        "cart-tax", "cart-delivery", "cart-total", "clear-cart"
    ].map(id => [id, makeElement()]));
    return {getElementById: id => elements.get(id), createElement: makeElement};
}

export const sampleCart = {
    items: [{item_id: "menu-1", name: "Pizza", quantity: 2, line_total: "30.00", available: true}],
    subtotal: "30.00", tax: "3.60", delivery_fee: "3.00", total: "36.60"
};

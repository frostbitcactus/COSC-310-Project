import test, {beforeEach} from "node:test";
import assert from "node:assert/strict";

const store = new Map();
globalThis.localStorage = {
    getItem: key => store.has(key) ? store.get(key) : null,
    setItem: (key, value) => store.set(key, String(value)),
    removeItem: key => store.delete(key),
};
globalThis.window = {location: {search: "", href: ""}};

const api = await import("../js/api.js");

const customer = {email: "liam@example.com", role: "customer"};
const tokenResponse = {access_token: "token-1", token_type: "bearer", expires_in: 3600, user: customer};
const jsonResponse = (status, data) => ({ok: status < 400, status, json: async () => data});

let requests;
let signedOut;

function respondWith(...responses) {
    globalThis.fetch = async (url, options) => {
        requests.push({url, options});
        return responses.shift();
    };
}

beforeEach(() => {
    store.clear();
    requests = [];
    signedOut = 0;
    api.onSignedOut(() => signedOut++);
});

test("signed-out requests are sent without credentials", async () => {
    respondWith(jsonResponse(200, []));

    await api.apiRequest("/restaurants");

    assert.equal(requests[0].url, "/restaurants");
    assert.equal(requests[0].options.headers.Authorization, undefined);
    assert.equal(api.getSignedInRole(), null);
});

test("login saves the token and user, but never the password", async () => {
    respondWith(jsonResponse(200, tokenResponse));

    const user = await api.login("liam@example.com", "Cedar-Forest");

    assert.deepEqual(user, customer);
    assert.equal(requests[0].url, "/auth/login");
    assert.equal(requests[0].options.method, "POST");
    assert.equal(requests[0].options.headers["Content-Type"], "application/json");
    assert.deepEqual(JSON.parse(requests[0].options.body), {email: "liam@example.com", password: "Cedar-Forest"});
    assert.equal(api.getSignedInRole(), "customer");
    assert.deepEqual(api.getSignedInUser(), customer);
    assert.ok(![...store.values()].some(value => value.includes("Cedar-Forest")));
});

test("signed-in requests attach the bearer token and keep other headers", async () => {
    api.saveSession(tokenResponse);
    respondWith(jsonResponse(200, {}));

    await api.apiRequest("/carts/me/items", {method: "POST", body: {quantity: 2}, headers: {"X-Test": "1"}});

    assert.equal(requests[0].options.headers.Authorization, "Bearer token-1");
    assert.equal(requests[0].options.headers["X-Test"], "1");
    assert.equal(requests[0].options.body, JSON.stringify({quantity: 2}));
});

test("a rejected login on a protected request signs the user out", async () => {
    api.saveSession(tokenResponse);
    respondWith(jsonResponse(401, {detail: "Account is deactivated"}));

    const response = await api.apiRequest("/auth/me");

    assert.equal(response.status, 401);
    assert.equal(api.getSession(), null);
    assert.equal(signedOut, 1);
});

test("forbidden responses keep the user signed in", async () => {
    api.saveSession(tokenResponse);
    respondWith(jsonResponse(403, {detail: "Only restaurant managers can perform this action"}));

    await api.apiRequest("/restaurants", {method: "POST", body: {}});

    assert.equal(api.getSignedInRole(), "customer");
    assert.equal(signedOut, 0);
});

test("an expired session is cleared and no token is sent", async () => {
    api.saveSession(tokenResponse, Date.now() - 3601 * 1000);
    respondWith(jsonResponse(200, {}));

    await api.apiRequest("/auth/me");

    assert.equal(requests[0].options.headers.Authorization, undefined);
    assert.equal(api.getSignedInUser(), null);
    assert.equal(store.size, 0);
});

test("a corrupted saved session is treated as signed out", () => {
    store.set("pakd.session", "{not json");

    assert.equal(api.getSession(), null);
    assert.equal(store.size, 0);
});

test("failed login reports the API message and status without saving a session", async () => {
    respondWith(jsonResponse(401, {detail: "Incorrect email or password"}));

    await assert.rejects(api.login("liam@example.com", "wrong"),
        error => error instanceof api.ApiError && error.status === 401 && error.message === "Incorrect email or password");
    assert.equal(api.getSession(), null);
    assert.equal(signedOut, 0);
});

test("registration returns the new user and reports validation and duplicate errors", async () => {
    respondWith(
        jsonResponse(201, customer),
        jsonResponse(409, {detail: "Email is already registered"}),
        jsonResponse(422, {detail: [{loc: ["body", "phone_number"], msg: "String should match pattern"}]}),
    );

    assert.deepEqual(await api.registerCustomer({email: "liam@example.com"}), customer);
    await assert.rejects(api.registerCustomer({}), {status: 409, message: "Email is already registered"});
    await assert.rejects(api.registerCustomer({}), {status: 422, message: "phone_number: String should match pattern"});
    assert.equal(api.getSession(), null);
});

test("requireSignIn returns the user only for allowed roles", () => {
    assert.equal(api.requireSignIn(), null);
    assert.equal(signedOut, 1);

    api.saveSession(tokenResponse);

    assert.deepEqual(api.requireSignIn(["customer"]), customer);
    assert.equal(api.requireSignIn(["restaurant_manager"]), null);
    assert.equal(signedOut, 2);
});

test("logout clears stored credentials and returns to the signed-out state", () => {
    api.saveSession(tokenResponse);

    api.logout();

    assert.equal(store.size, 0);
    assert.equal(api.getSignedInUser(), null);
    assert.equal(signedOut, 1);
});


const login = await import("../js/login.js");

const PAGE_IDS = ["signed-in", "signed-in-as", "sign-out", "sign-in-section", "register-section",
    "login-status", "login-form", "login-fields", "login-email", "login-password",
    "register-status", "register-form", "register-fields", "register-name", "register-email",
    "register-phone", "register-address", "register-password", "register-confirm", "account-nav"];

function makePage() {
    const elements = {};
    for (const id of PAGE_IDS) {
        elements[id] = {
            value: "", textContent: "", hidden: false, disabled: false, dataset: {}, listeners: {}, children: [],
            addEventListener(name, handler) {this.listeners[name] = handler;},
            replaceChildren(...children) {this.children = children;},
        };
    }
    return {
        elements,
        getElementById: id => elements[id],
        createElement: () => ({
            listeners: {},
            addEventListener(name, handler) {this.listeners[name] = handler;},
        }),
    };
}

function fakeAuth(overrides = {}) {
    const calls = [];
    return {
        calls,
        getSignedInUser: () => null,
        login: async (email, password) => {
            calls.push(["login", email, password]);
            return {role: "customer"};
        },
        registerCustomer: async details => {
            calls.push(["register", details]);
            return {email: details.email, role: "customer"};
        },
        logout: () => calls.push(["logout"]),
        ...overrides,
    };
}

async function submit(page, formId) {
    await page.elements[formId].listeners.submit({preventDefault() {}});
}

function fillRegistration(page, overrides = {}) {
    const values = {
        "register-name": " Ava Singh ", "register-email": "ava@example.com", "register-phone": "250-555-0177",
        "register-address": "88 Bernard Ave", "register-password": "Okanagan-Lake", "register-confirm": "Okanagan-Lake",
        ...overrides,
    };
    for (const [id, value] of Object.entries(values)) page.elements[id].value = value;
}

test("successful sign in navigates by role and clears the password field", async () => {
    const page = makePage();
    const visited = [];
    const auth = fakeAuth({login: async () => ({role: "restaurant_manager"})});
    login.setupLoginPage(page, auth, url => visited.push(url));
    page.elements["login-email"].value = " noah@example.com ";
    page.elements["login-password"].value = "Maple-Harbour";

    await submit(page, "login-form");

    assert.deepEqual(visited, ["./restaurant_manager_interface.html"]);
    assert.equal(page.elements["login-password"].value, "");
    assert.equal(page.elements["login-fields"].disabled, false);
    assert.equal(login.homeForRole("customer"), "./index.html");
    assert.equal(login.homeForRole("admin"), "./index.html");
});

test("failed sign in shows a message that does not say which field was wrong", async () => {
    const page = makePage();
    const visited = [];
    login.setupLoginPage(page, fakeAuth({
        login: async () => { throw new api.ApiError("Incorrect email or password", 401); },
    }), url => visited.push(url));
    page.elements["login-email"].value = "liam@example.com";
    page.elements["login-password"].value = "wrong";

    await submit(page, "login-form");

    assert.equal(page.elements["login-status"].textContent, "Incorrect email or password.");
    assert.equal(page.elements["login-status"].dataset.error, "true");
    assert.equal(page.elements["login-password"].value, "");
    assert.deepEqual(visited, []);
    assert.equal(login.loginErrorMessage({status: 403}), "This account has been deactivated.");
});

test("sign in with empty fields is not sent", async () => {
    const page = makePage();
    const auth = fakeAuth();
    login.setupLoginPage(page, auth, () => {});

    await submit(page, "login-form");

    assert.deepEqual(auth.calls, []);
    assert.equal(page.elements["login-status"].textContent, "Enter your email and password.");
});

test("registration sends trimmed details without the confirmation, then signs in", async () => {
    const page = makePage();
    const visited = [];
    const auth = fakeAuth();
    login.setupLoginPage(page, auth, url => visited.push(url));
    fillRegistration(page);

    await submit(page, "register-form");

    assert.deepEqual(auth.calls, [
        ["register", {full_name: "Ava Singh", email: "ava@example.com", phone_number: "250-555-0177",
            address: "88 Bernard Ave", password: "Okanagan-Lake"}],
        ["login", "ava@example.com", "Okanagan-Lake"],
    ]);
    assert.deepEqual(visited, ["./index.html"]);
    assert.equal(page.elements["register-password"].value, "");
    assert.equal(page.elements["register-confirm"].value, "");
});

test("registration shows validation feedback before sending", async () => {
    for (const [overrides, message] of [
        [{"register-address": "  "}, "Fill in every field."],
        [{"register-email": "ava.example.com"}, "Enter a valid email address."],
        [{"register-phone": "2505550177"}, "Use the phone format 250-555-0123."],
        [{"register-password": "short", "register-confirm": "short"}, "Use a password with at least 8 characters."],
        [{"register-confirm": "Different-1"}, "The passwords do not match."],
    ]) {
        const page = makePage();
        const auth = fakeAuth();
        login.setupLoginPage(page, auth, () => {});
        fillRegistration(page, overrides);

        await submit(page, "register-form");

        assert.deepEqual(auth.calls, []);
        assert.equal(page.elements["register-status"].textContent, message);
        assert.equal(page.elements["register-status"].dataset.error, "true");
    }
});

test("duplicate email and server validation errors are shown on the registration form", async () => {
    for (const [error, message] of [
        [new api.ApiError("Email is already registered", 409), "An account with this email already exists. Sign in instead."],
        [new api.ApiError("phone_number: String should match pattern", 422),
            "Could not create the account. phone_number: String should match pattern"],
    ]) {
        const page = makePage();
        const visited = [];
        login.setupLoginPage(page, fakeAuth({registerCustomer: async () => { throw error; }}), url => visited.push(url));
        fillRegistration(page);

        await submit(page, "register-form");

        assert.equal(page.elements["register-status"].textContent, message);
        assert.equal(page.elements["register-fields"].disabled, false);
        assert.deepEqual(visited, []);
    }
});

test("a signed-in visitor sees who they are and can sign out", () => {
    const page = makePage();
    const auth = fakeAuth({getSignedInUser: () => ({full_name: "Liam Vance", email: "liam@example.com"})});
    login.setupLoginPage(page, auth, () => {});

    assert.equal(page.elements["signed-in"].hidden, false);
    assert.equal(page.elements["sign-in-section"].hidden, true);
    assert.equal(page.elements["signed-in-as"].textContent, "Signed in as Liam Vance (liam@example.com).");

    page.elements["sign-out"].listeners.click();
    assert.deepEqual(auth.calls, [["logout"]]);
});

test("account navigation shows sign in or the user's name with sign out", () => {
    const signedOutPage = makePage();
    login.renderAccountNav(signedOutPage, fakeAuth());
    const [link] = signedOutPage.elements["account-nav"].children;
    assert.equal(link.href, "./login.html");

    const page = makePage();
    const auth = fakeAuth({getSignedInUser: () => ({full_name: "<b>Liam</b>"})});
    login.renderAccountNav(page, auth);
    const [name, button] = page.elements["account-nav"].children;
    assert.equal(name.textContent, "<b>Liam</b>");
    button.listeners.click();
    assert.deepEqual(auth.calls, [["logout"]]);
});

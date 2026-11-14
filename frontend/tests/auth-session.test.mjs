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

const customer = {id: "user-0c1a2b3c4d5e6f7", email: "liam@example.com", role: "customer"};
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

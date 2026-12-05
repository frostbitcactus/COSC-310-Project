import assert from "node:assert/strict"
import test from "node:test"
import {saveSession} from "../js/api.js"

globalThis.__TESTING__ = true

const originalDocument = globalThis.document
const originalLocalStorage = globalThis.localStorage

const storage = new Map()

globalThis.localStorage = {
    getItem(key)
    {
        return storage.get(key) ?? null
    },

    setItem(key, value)
    {
        storage.set(key, value)
    },

    removeItem(key)
    {
        storage.delete(key)
    }
}

globalThis.document = {
    getElementById()
    {
        return null
    }
}

const {checkReadyOrders} = await import("../js/delivery-management.js")

function mockResponse(status, data = null)
{
    return {
        status,
        ok: status >= 200 && status < 300,
        json: async () => data
    }
}

test("failed delivery creation can be retried on the next polling cycle", async () =>
{
    const originalFetch = globalThis.fetch

    saveSession({
        access_token: "test-token",
        expires_in: 3600,
        user: {
            role: "restaurant_manager",
            restaurant_id: "rest-1"
        }
    })

    let creationAttempts = 0

    globalThis.fetch = async (url, options = {}) =>
    {
        if(url === "/restaurants/rest-1/orders")
        {
            return mockResponse(200, [
                {
                    order_id: "order-1",
                    order_status: "ready_for_pickup"
                }
            ])
        }

        if(url === "/orders/order-1/delivery")
        {
            assert.equal(options.method, "POST")

            creationAttempts++

            if(creationAttempts === 1)
            {
                return mockResponse(503)
            }

            return mockResponse(201)
        }

        if(url === "/deliveries")
        {
            return mockResponse(200, [
                {
                    id: "delivery-1",
                    order_id: "order-1",
                    driver_id: null,
                    status: "pending"
                }
            ])
        }

        throw new Error(`Unexpected request: ${url}`)
    }

    try
    {
        await checkReadyOrders()

        assert.equal(creationAttempts, 1)

        await checkReadyOrders()

        assert.equal(creationAttempts, 2)
    }
    finally
    {
        globalThis.fetch = originalFetch
        storage.delete("pakd.session")

        if(originalLocalStorage === undefined)
        {
            delete globalThis.localStorage
        }
        else
        {
            globalThis.localStorage = originalLocalStorage
        }

        if(originalDocument === undefined)
        {
            delete globalThis.document
        }
        else
        {
            globalThis.document = originalDocument
        }

        delete globalThis.__TESTING__
    }
})

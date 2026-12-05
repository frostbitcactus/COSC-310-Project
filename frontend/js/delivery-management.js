
import {apiRequest, getSignedInUser} from "./api.js"
import {navigationTab} from "./restaurant-manager-navigation-tab.js"

const HttpStatus = Object.freeze({
    HTTP_STATUS_OK: 200,
    HTTP_STATUS_CREATED: 201,
    HTTP_STATUS_NO_CONTENT: 204,
    HTTP_STATUS_UNAUTHORIZED: 401,
    HTTP_STATUS_FORBIDDEN: 403,
    HTTP_STATUS_NOT_FOUND: 404,
    HTTP_STATUS_CONFLICT: 409,
    HTTP_STATUS_UNPROCESSABLE_ENTITY: 422
})

const READY_ORDER_STATUS = "ready_for_pickup"
const ORDER_CHECK_INTERVAL = 15000

let currentDeliveries = []
let availableDrivers = []
let creationInProgress = new Set()
let orderCheckRunning = false

function getRestaurantId()
{
    const user = getSignedInUser()

    if(!user || user.role !== "restaurant_manager" || !user.restaurant_id)
    {
        console.error("Restaurant manager or restaurant ID not found.")
        return null
    }

    return user.restaurant_id
}

function createDeliveryCard(delivery)
{
    let driverOptions = ""

    for(const driver of availableDrivers)
    {
        driverOptions += `
            <option value="${driver.id}">
                ${driver.name}
            </option>
        `
    }

    const driverSelection = delivery.driver_id
        ? `<option value="${delivery.driver_id}" selected>
                ${getDriverName(delivery.driver_id)}
           </option>`
        : `<option value="" selected>Select a driver</option>`

    return `
        <div class="delivery-card" data-delivery-id="${delivery.id}">

            <h3>Delivery #${delivery.id}</h3>

            <p>
                <strong>Order:</strong>
                ${delivery.order_id}
            </p>

            <p>
                <strong>Customer Name:</strong>
                <span class="customer-name">Loading...</span>
            </p>

            <p>
                <strong>Customer Email:</strong>
                <span class="customer-email">Loading...</span>
            </p>

            <p>
                <strong>Customer Address:</strong>
                <span class="customer-address">Loading...</span>
            </p>

            <p>
                <strong>Driver:</strong>
                ${delivery.driver_id
                    ? getDriverName(delivery.driver_id)
                    : "Unassigned"}
            </p>

            <p>
                <strong>Status:</strong>
                ${delivery.status}
            </p>

            <div class="delivery-actions">

                <select
                    class="driver-selection"
                    data-delivery-id="${delivery.id}">
                    ${driverSelection}
                    ${driverOptions}
                </select>

                <button
                    class="assign-driver-button"
                    data-delivery-id="${delivery.id}">
                    Assign Driver
                </button>

                <button
                    class="pickup-button"
                    data-delivery-id="${delivery.id}">
                    Pick Up
                </button>

                <button
                    class="complete-button"
                    data-delivery-id="${delivery.id}">
                    Complete
                </button>

            </div>

        </div>
    `
}

function getDriverName(driverId)
{
    const driver = availableDrivers.find(
        driver => driver.id === driverId
    )

    return driver ? driver.name : driverId
}

function displayDeliveries(deliveries)
{
    const deliveryContainer =
        document.getElementById("delivery-container")

    if(!deliveryContainer)
    {
        console.error("delivery-container not found")
        return
    }

    if(deliveries.length === 0)
    {
        deliveryContainer.innerHTML = "<p>No deliveries found.</p>"
        return
    }

    deliveryContainer.innerHTML = deliveries
        .map(delivery => createDeliveryCard(delivery))
        .join("")
}

async function getDrivers()
{
    try
    {
        const response = await apiRequest("/drivers")

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
                availableDrivers = await response.json()
                break

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                console.error("You must log in to retrieve drivers.")
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                console.error("Restaurant manager access required.")
                break

            default:
                console.error("Failed to retrieve drivers.")
                break
        }
    }
    catch(error)
    {
        console.error("Driver Retrieval Failed:", error)
    }
}

async function getDeliveryCustomer(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${encodeURIComponent(deliveryId)}/customer`
        )

        if(response.status === HttpStatus.HTTP_STATUS_OK)
        {
            return await response.json()
        }

        console.error(
            "Failed to retrieve customer information:",
            response.status
        )

        return null
    }
    catch(error)
    {
        console.error("Customer Retrieval Failed:", error)
        return null
    }
}

async function loadCustomerInformation()
{
    const deliveryContainer =
        document.getElementById("delivery-container")

    if(!deliveryContainer)
    {
        return
    }

    for(const delivery of currentDeliveries)
    {
        const customer = await getDeliveryCustomer(delivery.id)

        const deliveryCard = deliveryContainer.querySelector(
            `.delivery-card[data-delivery-id="${delivery.id}"]`
        )

        if(!deliveryCard)
        {
            continue
        }

        if(!customer)
        {
            deliveryCard.querySelector(".customer-name").textContent =
                "Unavailable"

            deliveryCard.querySelector(".customer-email").textContent =
                "Unavailable"

            deliveryCard.querySelector(".customer-address").textContent =
                "Unavailable"

            continue
        }

        deliveryCard.querySelector(".customer-name").textContent =
            customer.name

        deliveryCard.querySelector(".customer-email").textContent =
            customer.id

        deliveryCard.querySelector(".customer-address").textContent =
            customer.address
    }
}

async function getDeliveries()
{
    try
    {
        const response = await apiRequest("/deliveries")

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
                currentDeliveries = await response.json()
                displayDeliveries(currentDeliveries)
                await loadCustomerInformation()
                return true

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                console.error("You must log in to view deliveries.")
                return false

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                console.error("Restaurant manager access required.")
                return false

            default:
                console.error("Failed to retrieve deliveries.")
                return false
        }
    }
    catch(error)
    {
        console.error("Delivery Retrieval Failed:", error)
        return false
    }
}

async function getRestaurantOrders()
{
    const restaurantId = getRestaurantId()

    if(!restaurantId)
    {
        return null
    }

    try
    {
        const response = await apiRequest(
            `/restaurants/${encodeURIComponent(restaurantId)}/orders`
        )

        if(response.status === HttpStatus.HTTP_STATUS_OK)
        {
            return await response.json()
        }

        console.error(
            "Failed to retrieve restaurant orders:",
            response.status
        )

        return null
    }
    catch(error)
    {
        console.error("Order Retrieval Failed:", error)
        return null
    }
}

async function createDelivery(orderId)
{
    try
    {
        const response = await apiRequest(
            `/orders/${encodeURIComponent(orderId)}/delivery`,
            {
                method: "POST"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_CREATED:
                console.log(`Delivery created for order ${orderId}.`)
                return true

            case HttpStatus.HTTP_STATUS_CONFLICT:
                console.log(`Order ${orderId} already has a delivery or is no longer ready.`)
                return false

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                console.error("You must log in to create deliveries.")
                return false

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                console.error("You are not authorized to create this delivery.")
                return false

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                console.error(`Order ${orderId} was not found.`)
                return false

            default:
                console.error(
                    `Failed to create delivery for ${orderId}:`,
                    response.status
                )
                return false
        }
    }
    catch(error)
    {
        console.error("Delivery Creation Failed:", error)
        return false
    }
}


export async function checkReadyOrders()
{
    if(orderCheckRunning)
    {
        return
    }

    orderCheckRunning = true

    try
    {
        const orders = await getRestaurantOrders()

        if(!orders)
        {
            return
        }

        const existingOrderIds = new Set(
            currentDeliveries.map(delivery => delivery.order_id)
        )

        const readyOrders = orders.filter(order =>
            order.order_status === READY_ORDER_STATUS &&
            !existingOrderIds.has(order.order_id) &&
            !creationInProgress.has(order.order_id)
        )

        if(readyOrders.length === 0)
        {
            return
        }

        let deliveryCreated = false

        for(const order of readyOrders)
        {
            creationInProgress.add(order.order_id)

            try
            {
                const created = await createDelivery(order.order_id)

                if(created)
                {
                    deliveryCreated = true
                }
            }
            finally
            {
                creationInProgress.delete(order.order_id)
            }
        }

        if(deliveryCreated)
        {
            await getDeliveries()
        }
    }
    finally
    {
        orderCheckRunning = false
    }
}


async function assignDriver(deliveryId, driverId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${encodeURIComponent(deliveryId)}/assign/${encodeURIComponent(driverId)}`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
                console.log("Driver assigned successfully.")
                await getDeliveries()
                break

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                alert("You must log in to assign a driver.")
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                alert("You are not authorized to assign drivers.")
                break

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                alert("Delivery or driver not found.")
                break

            case HttpStatus.HTTP_STATUS_CONFLICT:
                alert("This delivery or driver cannot be assigned.")
                break

            case HttpStatus.HTTP_STATUS_UNPROCESSABLE_ENTITY:
                alert("Invalid driver information.")
                break

            default:
                alert("Failed to assign driver.")
                break
        }
    }
    catch(error)
    {
        console.error("Driver Assignment Failed:", error)
        alert("Unable to connect to server. Please try again.")
    }
}

async function pickupDelivery(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${encodeURIComponent(deliveryId)}/pickup`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            case HttpStatus.HTTP_STATUS_NO_CONTENT:
                console.log("Delivery picked up successfully.")
                await getDeliveries()
                break

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                alert("You must log in to update this delivery.")
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                alert("You are not authorized to update this delivery.")
                break

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                alert("Delivery not found.")
                break

            case HttpStatus.HTTP_STATUS_CONFLICT:
                alert("This delivery cannot be picked up.")
                break

            default:
                alert("Failed to pick up delivery.")
                break
        }
    }
    catch(error)
    {
        console.error("Pickup Failed:", error)
        alert("Unable to connect to server. Please try again.")
    }
}

async function completeDelivery(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${encodeURIComponent(deliveryId)}/complete`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            case HttpStatus.HTTP_STATUS_NO_CONTENT:
                console.log("Delivery completed successfully.")
                await getDeliveries()
                break

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                alert("You must log in to update this delivery.")
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                alert("You are not authorized to update this delivery.")
                break

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                alert("Delivery not found.")
                break

            case HttpStatus.HTTP_STATUS_CONFLICT:
                alert("This delivery cannot be completed.")
                break

            default:
                alert("Failed to complete delivery.")
                break
        }
    }
    catch(error)
    {
        console.error("Completion Failed:", error)
        alert("Unable to connect to server. Please try again.")
    }
}

function setupDeliveryEvents()
{
    const deliveryContainer =
        document.getElementById("delivery-container")

    if(!deliveryContainer)
    {
        console.error("delivery-container not found")
        return
    }

    deliveryContainer.addEventListener("click", event =>
    {
        const target = event.target.closest("button")

        if(!target)
        {
            return
        }

        const deliveryId = target.dataset.deliveryId

        if(target.classList.contains("assign-driver-button"))
        {
            const driverSelection = deliveryContainer.querySelector(
                `.driver-selection[data-delivery-id="${deliveryId}"]`
            )

            const driverId = driverSelection?.value

            if(!driverId)
            {
                alert("Please select a driver first.")
                return
            }

            assignDriver(deliveryId, driverId)
        }
        else if(target.classList.contains("pickup-button"))
        {
            pickupDelivery(deliveryId)
        }
        else if(target.classList.contains("complete-button"))
        {
            completeDelivery(deliveryId)
        }
    })
}

async function initializePage()
{
    console.log("Initializing Delivery Management Page")

    navigationTab()

    setupDeliveryEvents()

    await getDrivers()
    await getDeliveries()
    await checkReadyOrders()

    setInterval(async () =>
    {
        await checkReadyOrders()
    }, ORDER_CHECK_INTERVAL)
}

if(typeof document !== "undefined" && !globalThis.__TESTING__)
{
    initializePage()
}
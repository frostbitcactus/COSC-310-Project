
import {apiRequest} from "./api.js"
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


let currentDeliveries = []
let availableDrivers = []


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

    deliveryContainer.innerHTML = ""

    if(deliveries.length === 0)
    {
        deliveryContainer.innerHTML =
            "<p>No deliveries found.</p>"

        return
    }

    for(const delivery of deliveries)
    {
        deliveryContainer.innerHTML +=
            createDeliveryCard(delivery)
    }
}


async function getDrivers()
{
    try
    {
        const response = await apiRequest("/drivers")

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            {
                availableDrivers = await response.json()
                break
            }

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

    catch(errorType)
    {
        console.error("Driver Retrieval Failed:", errorType)
    }
}


async function getDeliveryCustomer(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${deliveryId}/customer`
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            {
                return await response.json()
            }

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                console.error("You must log in to retrieve customer information.")
                return null

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                console.error("You are not authorized to retrieve customer information.")
                return null

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                console.error("Delivery, order, or customer not found.")
                return null

            default:
                console.error(
                    "Failed to retrieve customer information:",
                    response.status
                )
                return null
        }
    }

    catch(errorType)
    {
        console.error("Customer Retrieval Failed:", errorType)
        return null
    }
}


async function loadCustomerInformation()
{
    const deliveryContainer =
        document.getElementById("delivery-container")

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

        if(customer === null)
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
        console.log("Fetching deliveries...")

        const response = await apiRequest("/deliveries")

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            {
                currentDeliveries = await response.json()

                displayDeliveries(currentDeliveries)

                await loadCustomerInformation()

                break
            }

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                console.error("You must log in to view deliveries.")
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                console.error("Restaurant manager access required.")
                break

            default:
                console.error("Failed to retrieve deliveries.")
                break
        }
    }

    catch(errorType)
    {
        console.error("Delivery Retrieval Failed:", errorType)
    }
}


async function assignDriver(deliveryId, driverId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${deliveryId}/assign/${driverId}`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            {
                console.log("Driver assigned successfully.")
                await getDeliveries()
                break
            }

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

    catch(errorType)
    {
        console.error("Driver Assignment Failed:", errorType)
        alert("Unable to connect to server. Please try again.")
    }
}


async function pickupDelivery(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${deliveryId}/pickup`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            case HttpStatus.HTTP_STATUS_NO_CONTENT:
            {
                console.log("Delivery picked up successfully.")
                await getDeliveries()
                break
            }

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

    catch(errorType)
    {
        console.error("Pickup Failed:", errorType)
        alert("Unable to connect to server. Please try again.")
    }
}


async function completeDelivery(deliveryId)
{
    try
    {
        const response = await apiRequest(
            `/deliveries/${deliveryId}/complete`,
            {
                method: "PATCH"
            }
        )

        switch(response.status)
        {
            case HttpStatus.HTTP_STATUS_OK:
            case HttpStatus.HTTP_STATUS_NO_CONTENT:
            {
                console.log("Delivery completed successfully.")
                await getDeliveries()
                break
            }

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

    catch(errorType)
    {
        console.error("Completion Failed:", errorType)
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
        const target = event.target

        if(target.classList.contains("assign-driver-button"))
        {
            const deliveryId = target.dataset.deliveryId

            const driverSelection = deliveryContainer.querySelector(
                `.driver-selection[data-delivery-id="${deliveryId}"]`
            )

            const driverId = driverSelection.value

            if(!driverId)
            {
                alert("Please select a driver first.")
                return
            }

            assignDriver(deliveryId, driverId)
        }


        if(target.classList.contains("pickup-button"))
        {
            const deliveryId = target.dataset.deliveryId

            pickupDelivery(deliveryId)
        }


        if(target.classList.contains("complete-button"))
        {
            const deliveryId = target.dataset.deliveryId

            completeDelivery(deliveryId)
        }
    })
}


async function initializePage()
{
    console.log("Initializing Delivery Management Page")

    navigationTab()

    await getDrivers()

    setupDeliveryEvents()

    await getDeliveries()
}


initializePage()
    
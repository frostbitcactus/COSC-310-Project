    import {apiRequest, logout, getSignedInUser} from "./api.js"
    let currentCustomer = null;

    const HttpStatus = Object.freeze({
    HTTP_STATUS_OK: 200,
    HTTP_STATUS_NO_CONTENT: 204,
    HTTP_STATUS_UNAUTHORIZED: 401,
    HTTP_STATUS_FORBIDDEN: 403,
    HTTP_STATUS_NOT_FOUND: 404,
    HTTP_STATUS_UNPROCESSABLE_ENTITY: 422,
    })

    function navigationTab()
    {
        const restaurantsButton = document.getElementById("restaurants-button")
        const ordersButton = document.getElementById("orders-button")
        const accountButton = document.getElementById("account-button")
        const cartButton = document.getElementById("cart-button")

        restaurantsButton.addEventListener("click", () => {window.location.href = "./index.html"})
        ordersButton.addEventListener("click", () => {window.location.href = "./order-history.html"})
        accountButton.addEventListener("click", () => {window.location.href = "./customer-profile.html"})
        cartButton.addEventListener("click", () => {window.location.href = "./cart.html"})
    }


    function createCustomerDictionary()
    {
        const customer = {
            full_name : document.getElementById("full-name").value.trim(),
            phone_number : document.getElementById("phone-number").value.trim(),
            address : document.getElementById("address").value.trim()
        }
        return customer
    }

    function displayCustomerInformation(customer)
    {
        document.getElementById("email").value = customer.email
        document.getElementById("full-name").value = customer.full_name
        document.getElementById("phone-number").value = customer.phone_number
        document.getElementById("address").value = customer.address
    }


    async function getCustomerInformation()
    {
        const messageResponse = document.getElementById("message-response")
        try
        {
            const response = await apiRequest("/customers/me")
            switch (response.status)
            {
                case HttpStatus.HTTP_STATUS_OK:
                {
                    const customer = await response.json()
                    currentCustomer = customer
                    displayCustomerInformation(customer)

                    messageResponse.textContent = ""
                    break
                }
     
                
                case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                    messageResponse.textContent = "You must log in to view your profile."
                    break
                
                default:
                    messageResponse.textContent = "Failed to Retrieve Customer Information."
                    break

            }
        }

        catch(errorType)
        {
            console.error("Response Failed: ", errorType)
            messageResponse.textContent  = "Unable to Connect to Server. Please Try Again."
        }
    }


    function updateCustomerFormEvent(event)
    {
        event.preventDefault()
        sendData()
    }


    function resetCustomerFormEvent(event)
    {
        event.preventDefault();
        if(currentCustomer)
            displayCustomerInformation(currentCustomer);
    }


    async function sendData()
    {
        const customer = createCustomerDictionary()
        const updateProfileButton = document.getElementById("update-profile-button")
        const messageResponse = document.getElementById("message-response")

        updateProfileButton.disabled = true
        messageResponse.textContent = "Saving Changes..."
        try
        {
            const response = await apiRequest("/customers/me", {
                method: "PATCH",
                body: customer
            })

            switch(response.status)
            {
                case HttpStatus.HTTP_STATUS_OK:
                {
                    const updatedCustomer = await response.json()
                    currentCustomer = updatedCustomer
                    displayCustomerInformation(updatedCustomer)
                    messageResponse.textContent = "Profile Updated Successfully."
                    break
                }
                
                case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                    messageResponse.textContent = "You must log in to update your profile."
                    break

                case HttpStatus.HTTP_STATUS_FORBIDDEN:
                    messageResponse.textContent = "You are not authorized to update this profile."
                    break

                case HttpStatus.HTTP_STATUS_UNPROCESSABLE_ENTITY:
                    messageResponse.textContent = "Invalid Information. Please Check Your Fields."
                    break

                default:
                    messageResponse.textContent = "Failed to Update Profile. Please Try Again."
                    break
            }
        }
        catch(errorType)
        {
            console.error("Response Failed: ", errorType)
            messageResponse.textContent = "Unable to Connect to Server. Please Try Again."
        }

        finally
        {
            updateProfileButton.disabled = false
        }
    }
    
    async function deactivateCustomerAccount()
    {
        let deactivationSuccessful = false
        const confirmed = confirm( "Are you sure you want to deactivate your account? You will no longer be able to access your account.")
        if(!confirmed)
        {
            return
        }

        const deactivateButton = document.getElementById("deactivate-account-button")
        const updateProfileButton = document.getElementById("update-profile-button")
        const messageResponse = document.getElementById("message-response")

        deactivateButton.disabled = true
        updateProfileButton.disabled = true
        messageResponse.textContent = "Deactivating Account..."

        try
        {
            const response = await apiRequest("/customers/me/deactivate", {method: "POST"})

        switch (response.status) 
        {
            case HttpStatus.HTTP_STATUS_OK:
            case HttpStatus.HTTP_STATUS_NO_CONTENT:
                deactivationSuccessful = true
                messageResponse.textContent = "Your account has been deactivated successfully. You are now signed out."
                signOutCustomer()
                break;

            case HttpStatus.HTTP_STATUS_UNAUTHORIZED:
                messageResponse.textContent = "You must be logged in to deactivate your account."
                break

            case HttpStatus.HTTP_STATUS_FORBIDDEN:
                messageResponse.textContent = "You are not authorized to deactivate this account."
                break

            case HttpStatus.HTTP_STATUS_NOT_FOUND:
                messageResponse.textContent = "Customer account not found."
                break

            default:
                messageResponse.textContent = "Failed to deactivate your account. Please try again."
                break
        }
        }

        catch(errorType)
        {
            console.error("Deactivation Failed: ", errorType)
            messageResponse.textContent = "Unable to Connect to Server. Please Try Again."
        }

        finally
        {
            if(!deactivationSuccessful)
            {
                deactivateButton.disabled = false
                updateProfileButton.disabled = false    
            }
            
        }
    }

    getCustomerInformation()
    navigationTab()
    const customerProfileForm = document.getElementById("customer-profile-form")
    const deactivateButton = document.getElementById("deactivate-account-button")

    if(customerProfileForm)
    {
        customerProfileForm.addEventListener("submit", updateCustomerFormEvent)
        customerProfileForm.addEventListener("reset",resetCustomerFormEvent)
    }

    if(deactivateButton)
    {
        deactivateButton.addEventListener("click",deactivateCustomerAccount)
    }
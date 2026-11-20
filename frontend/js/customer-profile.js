    // Temporary customer information for testing. Replace this with the authenticated user's information, still waiting for P1's authentication system.
    const CUSTOMER_EMAIL = "chloe.macleod.yyc@gmail.com"
    let currentCustomer = null;

    function navigationTab()
    {
        restaurantsButton.addEventListener("click", () => {console.log("Restaurants clicked")})
        ordersButton.addEventListener("click", () => {console.log("Orders clicked")})
        accountButton.addEventListener("click", () => {console.log("Account clicked")})
        cartButton.addEventListener("click", () => {console.log("Cart clicked")})
        signoutButton.addEventListener("click", () => {signOutCustomer()})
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

    // Temporary customer signout for testing. Replace this with the authenticated user's information, still waiting for P1's authentication system.
    // Keep function signature but change function definition while keeping setTimeout(() => {window.location.href ="./index.html"}, 2000)
    function signOutCustomer()
    {
        setTimeout(() => {window.location.href ="./index.html"}, 2000)
    }

    async function getCustomerInformation()
    {
        const messageResponse = document.getElementById("message-response")
        try
        {
            const response = await fetch(
                `/customers/${encodeURIComponent(CUSTOMER_EMAIL)}`,
                {
                    method: "GET",
                    headers: {
                        "Current-User-Email": CUSTOMER_EMAIL
                    }
                }
            )

            if(response.ok)
            {
                const customer = await response.json()
                currentCustomer = customer
                displayCustomerInformation(customer)

                messageResponse.textContent = ""
            }

            else if (response.status == 401)
            {
                messageResponse.textContent = "You must log in to view your profile."
            }

            else
            {
                messageResponse.textContent = "Failed to Retrieve Customer Information."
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
            const response = await fetch(
                `/customers/${encodeURIComponent(CUSTOMER_EMAIL)}`,
                {
                    method: "PATCH",
                    headers: {
                        "Content-Type": "application/json",
                        "Current-User-Email": CUSTOMER_EMAIL
                    },
                    body: JSON.stringify(customer)
                }
            )

            if(response.ok)
            {
                const updatedCustomer = await response.json()
                displayCustomerInformation(updatedCustomer)
                messageResponse.textContent = "Profile Updated Successfully."
            }

            else if(response.status === 401)
            {
                messageResponse.textContent = "You must log in to update your profile."
            }

            else if(response.status === 403)
            {
                messageResponse.textContent = "You are not authorized to update this profile."
            }

            else if(response.status === 422)
            {
                messageResponse.textContent = "Invalid Information. Please Check Your Fields."
            }

            else
            {
                messageResponse.textContent = "Failed to Update Profile. Please Try Again."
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
            const response = await fetch(
                `/customers/${encodeURIComponent(CUSTOMER_EMAIL)}/deactivate`,
                {
                    method: "POST",
                    headers: {
                        "Current-User-Email": CUSTOMER_EMAIL
                    }
                }
            )

            if(response.ok)
            {
                deactivationSuccessful = true
                messageResponse.textContent = "Your account has been deactivated successfully. You are now signed out."
                signOutCustomer()
            }

            else if(response.status === 401)
            {
                messageResponse.textContent = "You must be logged in to deactivate your account."
            }

            else if(response.status === 403)
            {
                messageResponse.textContent = "You are not authorized to deactivate this account."
            }

            else if(response.status === 404)
            {
                messageResponse.textContent = "Customer account not found."
            }

            else
            {
                messageResponse.textContent = "Failed to deactivate your account. Please try again."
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
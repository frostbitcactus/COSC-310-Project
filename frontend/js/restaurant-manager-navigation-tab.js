export function navigationTab()
{
    const menuButton = document.getElementById("menu-button")
    const ordersButton = document.getElementById("orders-button")
    const deliveriesButton = document.getElementById("deliveries-button")
    const createRestaurantButton = document.getElementById("create-restaurant-button")
    const updateRestaurantButton = document.getElementById("update-restaurant-button")

  
    menuButton.addEventListener("click", () => {window.location.href = "./restaurant_manager_interface.html"})
    ordersButton.addEventListener("click", () => {window.location.href = "./order-queue.html"})
    deliveriesButton.addEventListener("click", () => {window.location.href = "./delivery-management.html"})
    createRestaurantButton.addEventListener("click", () => {window.location.href = "./create_restaurant_form.html"}) 
    updateRestaurantButton.addEventListener("click", () => {window.location.href = "./update_restaurant_form.html"})
}
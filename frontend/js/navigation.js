import {getSignedInUser, logout} from "./api.js";

export function renderNavigation(document, user = getSignedInUser(), signOut = logout) {
    const host = document.getElementById("app-navigation");
    if (!host) return;
    const nav = document.createElement("nav");
    nav.className = "app-navigation";
    nav.setAttribute("aria-label", "Main navigation");

    function addLink(label, href, className = "") {
        const link = document.createElement("a");
        link.textContent = label;
        link.href = href;
        link.className = className;
        const currentPage = document.location?.pathname.split("/").pop() || "index.html";
        if (href === `./${currentPage}`) link.setAttribute("aria-current", "page");
        nav.append(link);
    }
    addLink("🍽 PAKD Lunch", "./index.html", "logo");
    addLink("Menu", "./index.html");
    if (user?.role === "customer") {
        addLink("Cart", "./cart.html");
        addLink("Orders", "./order-history.html");
        addLink("Profile", "./customer-profile.html");
    }
    if (["restaurant_manager", "admin"].includes(user?.role)) {
        addLink("Manage menu", "./restaurant_manager_interface.html");
        addLink("Orders", "./order-queue.html");
        addLink("Deliveries", "./delivery-management.html");
        addLink("Create restaurant", "./create_restaurant_form.html");
        addLink("Update restaurant", "./update_restaurant_form.html");
    }
    const account = document.createElement("span");
    account.id = "account-nav";
    account.className = "app-navigation-account";
    nav.append(account);
    if (user) {
        const name = document.createElement("span");
        name.textContent = user.full_name || user.email;
        account.append(name);
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "Sign out";
        button.addEventListener("click", signOut);
        account.append(button);
    } else {
        const link = document.createElement("a");
        link.href = "./login.html";
        link.textContent = "Sign in";
        account.append(link);
    }
    host.replaceChildren(nav);
}

if (typeof document !== "undefined") renderNavigation(document);

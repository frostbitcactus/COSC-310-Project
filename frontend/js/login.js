import {getSignedInUser, login, logout, registerCustomer} from "./api.js";

const PHONE_NUMBER_PATTERN = /^\d{3}-\d{3}-\d{4}$/;

const defaultAuth = {getSignedInUser, login, logout, registerCustomer};

export function homeForRole(role) {
    return role === "restaurant_manager" ? "./restaurant_manager_interface.html" : "./index.html";
}

export function loginErrorMessage(error) {
    if (error.status === 401) return "Incorrect email or password.";
    if (error.status === 403) return "This account has been deactivated.";
    return `Could not sign in. ${error.message}`;
}

export function registrationProblem(values) {
    if (Object.values(values).some(value => value.trim() === "")) return "Fill in every field.";
    if (!values.email.includes("@")) return "Enter a valid email address.";
    if (!PHONE_NUMBER_PATTERN.test(values.phone_number.trim())) return "Use the phone format 250-555-0123.";
    if (values.password.length < 8) return "Use a password with at least 8 characters.";
    if (values.password !== values.confirm_password) return "The passwords do not match.";
    return null;
}

export function registrationErrorMessage(error) {
    if (error.status === 409) return "An account with this email already exists. Sign in instead.";
    return `Could not create the account. ${error.message}`;
}

export function setupLoginPage(document, auth = defaultAuth, navigate = url => { window.location.href = url; }) {
    const element = id => document.getElementById(id);

    function showStatus(id, message, error = false) {
        element(id).textContent = message;
        element(id).dataset.error = String(error);
    }

    const user = auth.getSignedInUser();
    if (user) {
        element("signed-in").hidden = false;
        element("sign-in-section").hidden = true;
        element("register-section").hidden = true;
        element("signed-in-as").textContent = `Signed in as ${user.full_name} (${user.email}).`;
    }
    element("sign-out").addEventListener("click", () => auth.logout());

    element("login-form").addEventListener("submit", async event => {
        event.preventDefault();
        const email = element("login-email").value.trim();
        const password = element("login-password").value;
        if (!email || !password) {
            showStatus("login-status", "Enter your email and password.", true);
            return;
        }
        element("login-fields").disabled = true;
        showStatus("login-status", "Signing in...");
        try {
            const signedIn = await auth.login(email, password);
            showStatus("login-status", "Signed in.");
            navigate(homeForRole(signedIn.role));
        } catch (error) {
            showStatus("login-status", loginErrorMessage(error), true);
        } finally {
            element("login-password").value = "";
            element("login-fields").disabled = false;
        }
    });

    element("register-form").addEventListener("submit", async event => {
        event.preventDefault();
        const values = {
            full_name: element("register-name").value,
            email: element("register-email").value,
            phone_number: element("register-phone").value,
            address: element("register-address").value,
            password: element("register-password").value,
            confirm_password: element("register-confirm").value,
        };
        const problem = registrationProblem(values);
        if (problem) {
            showStatus("register-status", problem, true);
            return;
        }
        const {confirm_password, ...details} = values;
        element("register-fields").disabled = true;
        showStatus("register-status", "Creating account...");
        try {
            await auth.registerCustomer({
                ...details,
                full_name: details.full_name.trim(),
                email: details.email.trim(),
                phone_number: details.phone_number.trim(),
                address: details.address.trim(),
            });
            showStatus("register-status", "Account created. Signing in...");
            const signedIn = await auth.login(details.email.trim(), details.password);
            navigate(homeForRole(signedIn.role));
        } catch (error) {
            showStatus("register-status", registrationErrorMessage(error), true);
        } finally {
            element("register-password").value = "";
            element("register-confirm").value = "";
            element("register-fields").disabled = false;
        }
    });
}

export function renderAccountNav(document, auth = defaultAuth) {
    const container = document.getElementById("account-nav");
    if (!container) return;

    const user = auth.getSignedInUser();
    if (!user) {
        const link = document.createElement("a");
        link.href = "./login.html";
        link.textContent = "Sign in";
        container.replaceChildren(link);
        return;
    }

    const name = document.createElement("span");
    name.textContent = user.full_name;
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = "Sign out";
    button.addEventListener("click", () => auth.logout());
    container.replaceChildren(name, button);
}

if (typeof document !== "undefined") {
    if (document.getElementById("login-form")) {
        setupLoginPage(document);
    }
    renderAccountNav(document);
}

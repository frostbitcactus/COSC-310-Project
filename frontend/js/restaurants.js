import {
    getRestaurants,
    isMockMode
} from "./api.js";


let allRestaurants = [];

let selectedCuisine = "all";


/* -----------------------------------
   LOAD RESTAURANTS
----------------------------------- */

async function loadRestaurants() {

    const status =
        document.getElementById("status");

    try {

        allRestaurants =
            await getRestaurants();

        status.textContent = "";

        createCuisineFilters();

        filterRestaurants();

    } catch (error) {

        status.textContent =
            "Could not load restaurants.";

        console.error(error);
    }
}


/* -----------------------------------
   DISPLAY RESTAURANTS
----------------------------------- */

function displayRestaurants(restaurants) {

    const restaurantList =
        document.getElementById(
            "restaurant-list"
        );


    const resultCount =
        document.getElementById(
            "result-count"
        );


    restaurantList.innerHTML = "";


    resultCount.textContent =
        `${restaurants.length} restaurant${restaurants.length === 1 ? "" : "s"} found`;


    if (restaurants.length === 0) {

        restaurantList.innerHTML = `
            <div class="no-results">

                <h3>No restaurants found</h3>

                <p>
                    Try a different name or cuisine.
                </p>

            </div>
        `;

        return;
    }


    for (const restaurant of restaurants) {

        const card =
            document.createElement("article");


        card.className =
            "restaurant-card";


        const mockParameter =
            isMockMode()
                ? "&mock=true"
                : "";


        const emoji =
            getCuisineEmoji(
                restaurant.cuisine
            );


        const categories =
            createCategoryHTML(
                restaurant.menu_categories
            );


        card.innerHTML = `

            <div class="restaurant-banner">

                <span class="restaurant-emoji">
                    ${emoji}
                </span>

                <span class="cuisine-badge">
                    ${restaurant.cuisine}
                </span>

            </div>


            <div class="restaurant-info">

                <div class="restaurant-title-row">

                    <h3>
                        ${restaurant.name}
                    </h3>


                    <span class="rating">

                        ★
                        ${Number(restaurant.rating).toFixed(1)}

                        <span class="review-count">

                            (${restaurant.review_count})

                        </span>

                    </span>

                </div>


                <p class="restaurant-address">

                    📍 ${restaurant.address}

                </p>


                <div class="delivery-details">

                    <span class="delivery-pill">

                        🕒
                        ${restaurant.delivery_time_min}
                        -
                        ${restaurant.delivery_time_max}
                        min

                    </span>


                    <span class="delivery-pill">

                        🚗
                        ${formatMoney(
                            restaurant.delivery_fee
                        )}
                        delivery

                    </span>


                    <span class="delivery-pill">

                        🛍️
                        ${formatMoney(
                            restaurant.order_min_allowed_to_deliver
                        )}
                        minimum

                    </span>

                </div>


                <p class="menu-label">
                    MENU
                </p>


                <div class="menu-categories">

                    ${categories}

                </div>


                <a
                    class="view-button"
                    href="./restaurant.html?restaurant_id=${encodeURIComponent(restaurant.id)}${mockParameter}"
                >
                    View Restaurant
                </a>

            </div>
        `;


        restaurantList.appendChild(
            card
        );
    }
}


/* -----------------------------------
   MENU CATEGORY HTML
----------------------------------- */

function createCategoryHTML(categories) {

    if (
        !categories
        ||
        categories.length === 0
    ) {

        return `
            <span class="menu-category">
                Menu coming soon
            </span>
        `;
    }


    return categories
        .map(
            category => `
                <span class="menu-category">
                    ${category}
                </span>
            `
        )
        .join("");
}


/* -----------------------------------
   MONEY FORMAT
----------------------------------- */

function formatMoney(value) {

    return `$${Number(value).toFixed(2)}`;
}


/* -----------------------------------
   CUISINE EMOJIS
----------------------------------- */

function getCuisineEmoji(cuisine) {

    const cuisineEmojis = {

        italian: "🍕",

        japanese: "🍣",

        chinese: "🥟",

        indian: "🍛",

        mexican: "🌮",

        american: "🍔",

        korean: "🍜",

        thai: "🍜",

        greek: "🥙",

        french: "🥐",

        vietnamese: "🍜",

        mediterranean: "🥙",

        breakfast: "🥞",

        cafe: "☕"

    };


    return (
        cuisineEmojis[
            cuisine.toLowerCase()
        ]
        ||
        "🍽️"
    );
}


/* -----------------------------------
   CUISINE FILTER BUTTONS
----------------------------------- */

function createCuisineFilters() {

    const filterContainer =
        document.getElementById(
            "cuisine-filters"
        );


    filterContainer.innerHTML = "";


    const allButton =
        document.createElement("button");


    allButton.className =
        "filter-button active";


    allButton.textContent =
        "All";


    allButton.addEventListener(
        "click",
        () => {

            selectCuisine(
                "all",
                allButton
            );

        }
    );


    filterContainer.appendChild(
        allButton
    );


    const cuisines = [

        ...new Set(

            allRestaurants.map(
                restaurant =>
                    restaurant.cuisine
                        .toLowerCase()
            )

        )

    ];


    cuisines.sort();


    for (const cuisine of cuisines) {

        const button =
            document.createElement(
                "button"
            );


        button.className =
            "filter-button";


        button.textContent =
            capitalize(cuisine);


        button.addEventListener(
            "click",
            () => {

                selectCuisine(
                    cuisine,
                    button
                );

            }
        );


        filterContainer.appendChild(
            button
        );
    }
}


/* -----------------------------------
   SELECT CUISINE
----------------------------------- */

function selectCuisine(
    cuisine,
    button
) {

    selectedCuisine =
        cuisine;


    document
        .querySelectorAll(
            ".filter-button"
        )
        .forEach(
            filterButton => {

                filterButton
                    .classList
                    .remove("active");

            }
        );


    button
        .classList
        .add("active");


    filterRestaurants();
}


/* -----------------------------------
   SEARCH + FILTER
----------------------------------- */

function filterRestaurants() {

    const searchInput =
        document.getElementById(
            "search-input"
        );


    const searchText =
        searchInput.value
            .toLowerCase()
            .trim();


    const filteredRestaurants =
        allRestaurants.filter(
            restaurant => {


                /*
                    Project agreement says restaurant
                    filtering is case-insensitive
                    by name and cuisine.
                */

                const matchesSearch =

                    restaurant.name
                        .toLowerCase()
                        .includes(searchText)

                    ||

                    restaurant.cuisine
                        .toLowerCase()
                        .includes(searchText);


                const matchesCuisine =

                    selectedCuisine === "all"

                    ||

                    restaurant.cuisine
                        .toLowerCase()
                        === selectedCuisine;


                return (
                    matchesSearch
                    &&
                    matchesCuisine
                );

            }
        );


    displayRestaurants(
        filteredRestaurants
    );
}


/* -----------------------------------
   CAPITALIZE
----------------------------------- */

function capitalize(text) {

    return (
        text.charAt(0).toUpperCase()
        +
        text.slice(1)
    );
}


/* -----------------------------------
   SEARCH LISTENER
----------------------------------- */

const searchInput =
    document.getElementById(
        "search-input"
    );


searchInput.addEventListener(
    "input",
    filterRestaurants
);


/* -----------------------------------
   START
----------------------------------- */

loadRestaurants();
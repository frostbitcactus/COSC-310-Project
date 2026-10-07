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


    restaurantList.textContent = "";


    resultCount.textContent =
        `${restaurants.length} restaurant${restaurants.length === 1 ? "" : "s"} found`;


    if (restaurants.length === 0) {

        const noResults =
            document.createElement("div");

        noResults.className =
            "no-results";


        const heading =
            document.createElement("h3");

        heading.textContent =
            "No restaurants found";


        const message =
            document.createElement("p");

        message.textContent =
            "Try a different name or cuisine.";


        noResults.append(
            heading,
            message
        );


        restaurantList.appendChild(
            noResults
        );

        return;
    }


    for (const restaurant of restaurants) {

        const card =
            createRestaurantCard(
                restaurant
            );

        restaurantList.appendChild(
            card
        );
    }
}


/* -----------------------------------
   CREATE RESTAURANT CARD
----------------------------------- */

function createRestaurantCard(restaurant) {

    const card =
        document.createElement("article");

    card.className =
        "restaurant-card";


    /* -------------------------------
       CARD BANNER
    ------------------------------- */

    const banner =
        document.createElement("div");

    banner.className =
        "restaurant-banner";


    const emoji =
        document.createElement("span");

    emoji.className =
        "restaurant-emoji";

    emoji.textContent =
        getCuisineEmoji(
            restaurant.cuisine
        );


    const cuisineBadge =
        document.createElement("span");

    cuisineBadge.className =
        "cuisine-badge";

    cuisineBadge.textContent =
        restaurant.cuisine
        || "Cuisine not available";


    banner.append(
        emoji,
        cuisineBadge
    );


    /* -------------------------------
       CARD INFORMATION
    ------------------------------- */

    const info =
        document.createElement("div");

    info.className =
        "restaurant-info";


    const titleRow =
        document.createElement("div");

    titleRow.className =
        "restaurant-title-row";


    const name =
        document.createElement("h3");

    name.textContent =
        restaurant.name
        || "Unnamed restaurant";


    const rating =
        document.createElement("span");

    rating.className =
        "rating";


    if (isNumber(restaurant.rating)) {

        rating.textContent =
            `★ ${Number(restaurant.rating).toFixed(1)}`;


        if (
            restaurant.review_count !== undefined
            &&
            restaurant.review_count !== null
        ) {

            const reviewCount =
                document.createElement("span");

            reviewCount.className =
                "review-count";

            reviewCount.textContent =
                ` (${restaurant.review_count})`;

            rating.appendChild(
                reviewCount
            );
        }

    } else {

        rating.textContent =
            "Rating not available";
    }


    titleRow.append(
        name,
        rating
    );


    /* -------------------------------
       ADDRESS
    ------------------------------- */

    const address =
        document.createElement("p");

    address.className =
        "restaurant-address";

    address.textContent =
        `📍 ${restaurant.address || "Address not available"}`;


    /* -------------------------------
       DELIVERY INFORMATION
    ------------------------------- */

    const deliveryDetails =
        document.createElement("div");

    deliveryDetails.className =
        "delivery-details";


    const deliveryTime =
        document.createElement("span");

    deliveryTime.className =
        "delivery-pill";


    if (
        isNumber(restaurant.delivery_time_min)
        &&
        isNumber(restaurant.delivery_time_max)
    ) {

        deliveryTime.textContent =
            `🕒 ${restaurant.delivery_time_min}-${restaurant.delivery_time_max} min`;

    } else {

        deliveryTime.textContent =
            "🕒 Time not available";
    }


    const deliveryFee =
        document.createElement("span");

    deliveryFee.className =
        "delivery-pill";


    if (isNumber(restaurant.delivery_fee)) {

        deliveryFee.textContent =
            `🚗 ${formatMoney(restaurant.delivery_fee)} delivery`;

    } else {

        deliveryFee.textContent =
            "🚗 Delivery fee not available";
    }


    const minimumOrder =
        document.createElement("span");

    minimumOrder.className =
        "delivery-pill";


    if (
        isNumber(
            restaurant.order_min_allowed_to_deliver
        )
    ) {

        minimumOrder.textContent =
            `🛍️ ${formatMoney(
                restaurant.order_min_allowed_to_deliver
            )} minimum`;

    } else {

        minimumOrder.textContent =
            "🛍️ Minimum not available";
    }


    deliveryDetails.append(
        deliveryTime,
        deliveryFee,
        minimumOrder
    );


    /* -------------------------------
       MENU CATEGORIES
    ------------------------------- */

    const menuLabel =
        document.createElement("p");

    menuLabel.className =
        "menu-label";

    menuLabel.textContent =
        "MENU";


    const menuCategories =
        document.createElement("div");

    menuCategories.className =
        "menu-categories";


    if (
        Array.isArray(
            restaurant.menu_categories
        )
        &&
        restaurant.menu_categories.length > 0
    ) {

        for (
            const category
            of restaurant.menu_categories
        ) {

            const categoryElement =
                document.createElement("span");

            categoryElement.className =
                "menu-category";

            categoryElement.textContent =
                category;

            menuCategories.appendChild(
                categoryElement
            );
        }

    } else {

        const unavailable =
            document.createElement("span");

        unavailable.className =
            "menu-category";

        unavailable.textContent =
            "Menu categories not available";

        menuCategories.appendChild(
            unavailable
        );
    }


    /* -------------------------------
       VIEW RESTAURANT BUTTON
    ------------------------------- */

    const viewButton =
        document.createElement("a");

    viewButton.className =
        "view-button";

    viewButton.textContent =
        "View Restaurant";


    const mockParameter =
        isMockMode()
            ? "&mock=true"
            : "";


    viewButton.href =
        `./restaurant.html?restaurant_id=${encodeURIComponent(
            restaurant.id
        )}${mockParameter}`;


    /* -------------------------------
       PUT CARD TOGETHER
    ------------------------------- */

    info.append(
        titleRow,
        address,
        deliveryDetails,
        menuLabel,
        menuCategories,
        viewButton
    );


    card.append(
        banner,
        info
    );


    return card;
}


/* -----------------------------------
   NUMBER CHECK
----------------------------------- */

function isNumber(value) {

    return (
        value !== undefined
        &&
        value !== null
        &&
        value !== ""
        &&
        Number.isFinite(
            Number(value)
        )
    );
}


/* -----------------------------------
   MONEY FORMAT
----------------------------------- */

function formatMoney(value) {

    return `$${Number(value).toFixed(2)}`;
}


/* -----------------------------------
   CUISINE EMOJI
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


    if (!cuisine) {

        return "🍽️";
    }


    return (
        cuisineEmojis[
            cuisine.toLowerCase()
        ]
        ||
        "🍽️"
    );
}


/* -----------------------------------
   CUISINE FILTERS
----------------------------------- */

function createCuisineFilters() {

    const filterContainer =
        document.getElementById(
            "cuisine-filters"
        );


    filterContainer.textContent = "";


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

            allRestaurants
                .map(
                    restaurant =>
                        restaurant.cuisine
                            ?.toLowerCase()
                )
                .filter(Boolean)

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


    button.classList.add(
        "active"
    );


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

                const name =
                    restaurant.name
                        ?.toLowerCase()
                    || "";


                const cuisine =
                    restaurant.cuisine
                        ?.toLowerCase()
                    || "";


                const matchesSearch =

                    name.includes(
                        searchText
                    )

                    ||

                    cuisine.includes(
                        searchText
                    );


                const matchesCuisine =

                    selectedCuisine === "all"

                    ||

                    cuisine ===
                        selectedCuisine;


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
   SEARCH EVENT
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
   START PAGE
----------------------------------- */

loadRestaurants();
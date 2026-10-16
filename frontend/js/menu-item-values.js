export function readItemValues(values) {
    const item = {
        name: values.name.trim(),
        menu_category: values.menu_category.trim(),
        original_price: Number(values.original_price),
        description: values.description.trim(),
        discount_fraction: Number(values.discount_fraction),
        picture_path: values.picture_path.trim(),
        available: values.available,
    };
    if (!item.name || !item.menu_category || !item.picture_path) {
        throw new Error("Enter a name, category, and picture path.");
    }
    if (String(values.original_price).trim() === "" ||
        !Number.isFinite(item.original_price) || item.original_price < 0) {
        throw new Error("Enter a price of zero or more.");
    }
    if (String(values.discount_fraction).trim() === "" ||
        !Number.isFinite(item.discount_fraction) ||
        item.discount_fraction < 0 || item.discount_fraction > 1) {
        throw new Error("Enter a discount fraction between 0 and 1.");
    }
    return item;
}

export function changedFields(item, original) {
    const changes = {};
    for (const [field, value] of Object.entries(item)) {
        if (value !== original[field]) {
            changes[field] = value;
        }
    }
    return changes;
}

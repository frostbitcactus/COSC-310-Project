const money = new Intl.NumberFormat("en-CA", {style: "currency", currency: "CAD"});

const REPORTS = [
    {
        path: "/reports/revenue-by-restaurant",
        table: "revenue-rows",
        empty: "No delivered orders yet.",
        cells: row => [row.restaurant_name ?? row.restaurant_id, money.format(row.revenue)],
    },
    {
        path: "/reports/top-menu-items",
        table: "top-item-rows",
        empty: "No orders yet.",
        cells: row => [row.name, String(row.quantity)],
    },
    {
        path: "/reports/order-counts",
        table: "status-rows",
        empty: "No orders yet.",
        cells: row => [row.status, String(row.count)],
    },
];

function addRow(document, table, values) {
    const row = document.createElement("tr");
    for (const value of values) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.append(cell);
    }
    table.append(row);
}

export async function loadReports(document, request = fetch) {
    const message = document.getElementById("reports-message");
    try {
        for (const report of REPORTS) {
            const response = await request(report.path);
            if (!response.ok) {
                const errors = {
                    401: "Sign in as an admin to view reports.",
                    403: "Only admins can view reports.",
                };
                message.textContent = errors[response.status] ?? "Could not load reports.";
                return;
            }
            const rows = await response.json();
            const table = document.getElementById(report.table);
            if (rows.length === 0) {
                addRow(document, table, [report.empty]);
            }
            for (const row of rows) {
                addRow(document, table, report.cells(row));
            }
        }
        document.getElementById("reports").hidden = false;
        message.textContent = "";
    } catch {
        message.textContent = "Could not load reports.";
    }
}

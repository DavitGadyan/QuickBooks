"""Catalog of the MCP tools exposed by ``mcp_server.py``.

This is the single source of truth for the *descriptions and grouping* shown in
the dashboard's "MCP Tools" panel (served at ``GET /api/tools``). The actual tool
implementations live in ``mcp_server.py`` with matching names.
"""

from __future__ import annotations

from typing import Any

# group -> list of (tool_name, one-line description)
TOOL_GROUPS: dict[str, list[tuple[str, str]]] = {
    "Company & Utilities": [
        ("get_company_info", "Read the connected company's profile and preferences."),
        ("run_query", "Run a raw QuickBooks SQL-like query (SELECT ... FROM Entity)."),
    ],
    "Customers": [
        ("list_customers", "List customers, optionally filtered by name."),
        ("get_customer", "Read a single customer by id."),
        ("create_customer", "Create a new customer."),
        ("update_customer", "Update an existing customer (sparse)."),
        ("deactivate_customer", "Make a customer inactive."),
    ],
    "Invoices": [
        ("list_invoices", "List invoices, newest first."),
        ("get_invoice", "Read a single invoice by id."),
        ("create_invoice", "Create an invoice for a customer."),
        ("update_invoice", "Update an existing invoice."),
        ("delete_invoice", "Delete an invoice."),
        ("send_invoice", "Email an invoice to a recipient."),
        ("void_invoice", "Void an invoice (keeps the record, zeros the amount)."),
    ],
    "Payments": [
        ("list_payments", "List received payments."),
        ("get_payment", "Read a single payment by id."),
        ("create_payment", "Record a customer payment."),
        ("delete_payment", "Delete a payment."),
    ],
    "Items / Products": [
        ("list_items", "List products and services."),
        ("get_item", "Read a single item by id."),
        ("create_item", "Create a product or service item."),
        ("update_item", "Update an existing item."),
    ],
    "Vendors": [
        ("list_vendors", "List vendors."),
        ("get_vendor", "Read a single vendor by id."),
        ("create_vendor", "Create a new vendor."),
        ("update_vendor", "Update an existing vendor."),
    ],
    "Bills & Expenses": [
        ("list_bills", "List vendor bills."),
        ("create_bill", "Create a vendor bill."),
        ("pay_bill", "Record a bill payment."),
        ("list_expenses", "List expenses / purchases."),
        ("create_expense", "Record a cash/card/check expense (Purchase)."),
    ],
    "Estimates": [
        ("list_estimates", "List estimates / quotes."),
        ("create_estimate", "Create an estimate for a customer."),
    ],
    "Accounts": [
        ("list_accounts", "List the chart of accounts."),
        ("get_account", "Read a single account by id."),
        ("create_account", "Create a new ledger account."),
    ],
    "Reports": [
        ("report_profit_and_loss", "Profit & Loss report for a date range."),
        ("report_balance_sheet", "Balance Sheet as of a date."),
        ("report_cash_flow", "Cash Flow statement for a date range."),
        ("report_trial_balance", "Trial Balance report."),
        ("report_ar_aging", "Accounts Receivable aging summary."),
        ("report_ap_aging", "Accounts Payable aging summary."),
        ("report_general", "Run any report by name with custom params."),
    ],
}


def tool_catalog() -> dict[str, Any]:
    """Flat + grouped view of the catalog for the API."""
    groups = [
        {
            "group": group,
            "tools": [{"name": name, "description": desc} for name, desc in tools],
        }
        for group, tools in TOOL_GROUPS.items()
    ]
    total = sum(len(tools) for tools in TOOL_GROUPS.values())
    return {"total": total, "groups": groups}

"""QuickBooks Online MCP server.

Exposes the QuickBooks API as Model Context Protocol tools so Claude (or any MCP
client) can read and write accounting data. Shares the same async
:class:`QuickBooksClient` — and the same ``tokens.json`` — as the FastAPI backend,
so connecting once in the dashboard authorizes the MCP server too.

Run it:
    python mcp_server.py                 # stdio (Claude Desktop)
    mcp dev mcp_server.py                # MCP Inspector for local testing

Register in claude_desktop_config.json:
    {
      "mcpServers": {
        "quickbooks": {
          "command": "python",
          "args": ["/ABSOLUTE/PATH/backend/mcp_server.py"],
          "env": {"QBO_CLIENT_ID": "...", "QBO_CLIENT_SECRET": "...",
                  "QBO_ENVIRONMENT": "sandbox"}
        }
      }
    }
"""

from __future__ import annotations

import os
import sys
from typing import Any, Optional

# Make ``app`` importable whether launched as a script or via ``mcp dev``.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from app.config import settings  # noqa: E402
from app.qbo_client import NotConnectedError, QuickBooksClient, QuickBooksError  # noqa: E402

mcp = FastMCP("QuickBooks")
client = QuickBooksClient(settings)


# ---------------------------------------------------------------------- #
# Helpers
# ---------------------------------------------------------------------- #
async def _run(coro) -> Any:
    """Await a client call, converting connection/API errors to a clean payload."""
    try:
        return await coro
    except NotConnectedError as exc:
        return {
            "error": "not_connected",
            "message": str(exc),
            "hint": "Open the dashboard and click 'Connect QuickBooks', or run the OAuth flow.",
        }
    except QuickBooksError as exc:
        return {"error": "quickbooks_error", "message": str(exc)}


async def _sync_token(entity: str, entity_id: str) -> str:
    ent = await client.get_entity(entity, entity_id)
    return str(ent.get("SyncToken", "0"))


def _compact(d: dict[str, Any]) -> dict[str, Any]:
    """Drop keys whose value is None so we send only what the caller supplied."""
    return {k: v for k, v in d.items() if v is not None}


def _sales_lines(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build SalesItemLineDetail lines for invoices/estimates."""
    out = []
    for ln in lines:
        qty = ln.get("quantity")
        unit_price = ln.get("unit_price")
        amount = ln.get("amount")
        if amount is None and qty is not None and unit_price is not None:
            amount = qty * unit_price
        detail = _compact(
            {
                "ItemRef": {"value": str(ln["item_id"])} if ln.get("item_id") else {"value": "1"},
                "Qty": qty,
                "UnitPrice": unit_price,
            }
        )
        out.append(
            _compact(
                {
                    "DetailType": "SalesItemLineDetail",
                    "Amount": amount or 0,
                    "Description": ln.get("description"),
                    "SalesItemLineDetail": detail,
                }
            )
        )
    return out


def _account_lines(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build AccountBasedExpenseLineDetail lines for bills/expenses."""
    out = []
    for ln in lines:
        out.append(
            _compact(
                {
                    "DetailType": "AccountBasedExpenseLineDetail",
                    "Amount": ln.get("amount", 0),
                    "Description": ln.get("description"),
                    "AccountBasedExpenseLineDetail": {
                        "AccountRef": {"value": str(ln["account_id"])}
                    },
                }
            )
        )
    return out


# ====================================================================== #
# Company & utilities
# ====================================================================== #
@mcp.tool()
async def get_company_info() -> Any:
    """Read the connected company's profile (name, address, fiscal settings)."""
    return await _run(client.company_info())


@mcp.tool()
async def run_query(statement: str) -> Any:
    """Run a raw QuickBooks query, e.g. "SELECT * FROM Invoice WHERE Balance > '0'".

    One entity per statement; entity names are case-sensitive; MAXRESULTS caps at 1000.
    """
    return await _run(client.query_raw(statement))


# ====================================================================== #
# Customers
# ====================================================================== #
@mcp.tool()
async def list_customers(name_contains: Optional[str] = None, limit: int = 50) -> Any:
    """List customers, optionally filtering by a substring of the display name."""
    where = f"WHERE DisplayName LIKE '%{name_contains}%' " if name_contains else ""
    return await _run(client.query(f"SELECT * FROM Customer {where}ORDERBY DisplayName MAXRESULTS {limit}"))


@mcp.tool()
async def get_customer(customer_id: str) -> Any:
    """Read a single customer by id."""
    return await _run(client.get_entity("Customer", customer_id))


@mcp.tool()
async def create_customer(
    display_name: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    company_name: Optional[str] = None,
    given_name: Optional[str] = None,
    family_name: Optional[str] = None,
) -> Any:
    """Create a customer. ``display_name`` must be unique."""
    body = _compact(
        {
            "DisplayName": display_name,
            "CompanyName": company_name,
            "GivenName": given_name,
            "FamilyName": family_name,
            "PrimaryEmailAddr": {"Address": email} if email else None,
            "PrimaryPhone": {"FreeFormNumber": phone} if phone else None,
        }
    )
    return await _run(client.create_entity("Customer", body))


@mcp.tool()
async def update_customer(customer_id: str, fields: dict[str, Any]) -> Any:
    """Sparse-update a customer. ``fields`` are raw QBO Customer fields to change."""
    token = await _sync_token("Customer", customer_id)
    body = {"Id": customer_id, "SyncToken": token, "sparse": True, **fields}
    return await _run(client.update_entity("Customer", body))


@mcp.tool()
async def deactivate_customer(customer_id: str) -> Any:
    """Make a customer inactive (QBO does not hard-delete customers)."""
    token = await _sync_token("Customer", customer_id)
    body = {"Id": customer_id, "SyncToken": token, "sparse": True, "Active": False}
    return await _run(client.update_entity("Customer", body))


# ====================================================================== #
# Invoices
# ====================================================================== #
@mcp.tool()
async def list_invoices(limit: int = 25, unpaid_only: bool = False) -> Any:
    """List invoices, newest first. Set ``unpaid_only`` for open balances only."""
    where = "WHERE Balance > '0' " if unpaid_only else ""
    return await _run(client.query(f"SELECT * FROM Invoice {where}ORDERBY TxnDate DESC MAXRESULTS {limit}"))


@mcp.tool()
async def get_invoice(invoice_id: str) -> Any:
    """Read a single invoice by id."""
    return await _run(client.get_entity("Invoice", invoice_id))


@mcp.tool()
async def create_invoice(customer_id: str, lines: list[dict[str, Any]]) -> Any:
    """Create an invoice.

    ``lines`` is a list like ``[{"item_id": "1", "quantity": 2, "unit_price": 50,
    "description": "..."}]``. Provide ``amount`` directly if you don't have item/qty.
    """
    body = {"CustomerRef": {"value": str(customer_id)}, "Line": _sales_lines(lines)}
    return await _run(client.create_entity("Invoice", body))


@mcp.tool()
async def update_invoice(invoice_id: str, fields: dict[str, Any]) -> Any:
    """Sparse-update an invoice with raw QBO Invoice ``fields``."""
    token = await _sync_token("Invoice", invoice_id)
    body = {"Id": invoice_id, "SyncToken": token, "sparse": True, **fields}
    return await _run(client.update_entity("Invoice", body))


@mcp.tool()
async def delete_invoice(invoice_id: str) -> Any:
    """Permanently delete an invoice."""
    token = await _sync_token("Invoice", invoice_id)
    return await _run(
        client.request("POST", "invoice", params={"operation": "delete"},
                       json={"Id": invoice_id, "SyncToken": token})
    )


@mcp.tool()
async def send_invoice(invoice_id: str, email: Optional[str] = None) -> Any:
    """Email an invoice. Uses the invoice's billing email unless ``email`` is given."""
    params = {"sendTo": email} if email else None
    return await _run(client.request("POST", f"invoice/{invoice_id}/send", params=params))


@mcp.tool()
async def void_invoice(invoice_id: str) -> Any:
    """Void an invoice (keeps the record, zeros the amount)."""
    token = await _sync_token("Invoice", invoice_id)
    return await _run(
        client.request("POST", "invoice", params={"operation": "void"},
                       json={"Id": invoice_id, "SyncToken": token})
    )


# ====================================================================== #
# Payments
# ====================================================================== #
@mcp.tool()
async def list_payments(limit: int = 25) -> Any:
    """List received customer payments, newest first."""
    return await _run(client.query(f"SELECT * FROM Payment ORDERBY TxnDate DESC MAXRESULTS {limit}"))


@mcp.tool()
async def get_payment(payment_id: str) -> Any:
    """Read a single payment by id."""
    return await _run(client.get_entity("Payment", payment_id))


@mcp.tool()
async def create_payment(customer_id: str, amount: float, invoice_id: Optional[str] = None) -> Any:
    """Record a customer payment, optionally applied to a specific invoice."""
    body: dict[str, Any] = {"CustomerRef": {"value": str(customer_id)}, "TotalAmt": amount}
    if invoice_id:
        body["Line"] = [
            {
                "Amount": amount,
                "LinkedTxn": [{"TxnId": str(invoice_id), "TxnType": "Invoice"}],
            }
        ]
    return await _run(client.create_entity("Payment", body))


@mcp.tool()
async def delete_payment(payment_id: str) -> Any:
    """Delete a payment."""
    token = await _sync_token("Payment", payment_id)
    return await _run(
        client.request("POST", "payment", params={"operation": "delete"},
                       json={"Id": payment_id, "SyncToken": token})
    )


# ====================================================================== #
# Items / products
# ====================================================================== #
@mcp.tool()
async def list_items(limit: int = 50) -> Any:
    """List products and services."""
    return await _run(client.query(f"SELECT * FROM Item ORDERBY Name MAXRESULTS {limit}"))


@mcp.tool()
async def get_item(item_id: str) -> Any:
    """Read a single item by id."""
    return await _run(client.get_entity("Item", item_id))


@mcp.tool()
async def create_item(
    name: str,
    item_type: str = "Service",
    income_account_id: Optional[str] = None,
    unit_price: Optional[float] = None,
) -> Any:
    """Create a product/service item. ``item_type`` is Service, Inventory, or NonInventory.

    QBO requires an income account for sellable items — pass ``income_account_id``.
    """
    body = _compact(
        {
            "Name": name,
            "Type": item_type,
            "UnitPrice": unit_price,
            "IncomeAccountRef": {"value": str(income_account_id)} if income_account_id else None,
        }
    )
    return await _run(client.create_entity("Item", body))


@mcp.tool()
async def update_item(item_id: str, fields: dict[str, Any]) -> Any:
    """Sparse-update an item with raw QBO Item ``fields``."""
    token = await _sync_token("Item", item_id)
    body = {"Id": item_id, "SyncToken": token, "sparse": True, **fields}
    return await _run(client.update_entity("Item", body))


# ====================================================================== #
# Vendors
# ====================================================================== #
@mcp.tool()
async def list_vendors(limit: int = 50) -> Any:
    """List vendors."""
    return await _run(client.query(f"SELECT * FROM Vendor ORDERBY DisplayName MAXRESULTS {limit}"))


@mcp.tool()
async def get_vendor(vendor_id: str) -> Any:
    """Read a single vendor by id."""
    return await _run(client.get_entity("Vendor", vendor_id))


@mcp.tool()
async def create_vendor(
    display_name: str,
    email: Optional[str] = None,
    phone: Optional[str] = None,
    company_name: Optional[str] = None,
) -> Any:
    """Create a vendor."""
    body = _compact(
        {
            "DisplayName": display_name,
            "CompanyName": company_name,
            "PrimaryEmailAddr": {"Address": email} if email else None,
            "PrimaryPhone": {"FreeFormNumber": phone} if phone else None,
        }
    )
    return await _run(client.create_entity("Vendor", body))


@mcp.tool()
async def update_vendor(vendor_id: str, fields: dict[str, Any]) -> Any:
    """Sparse-update a vendor with raw QBO Vendor ``fields``."""
    token = await _sync_token("Vendor", vendor_id)
    body = {"Id": vendor_id, "SyncToken": token, "sparse": True, **fields}
    return await _run(client.update_entity("Vendor", body))


# ====================================================================== #
# Bills & expenses
# ====================================================================== #
@mcp.tool()
async def list_bills(limit: int = 25) -> Any:
    """List vendor bills, newest first."""
    return await _run(client.query(f"SELECT * FROM Bill ORDERBY TxnDate DESC MAXRESULTS {limit}"))


@mcp.tool()
async def create_bill(vendor_id: str, lines: list[dict[str, Any]]) -> Any:
    """Create a vendor bill.

    ``lines`` like ``[{"account_id": "63", "amount": 120.0, "description": "..."}]``
    (each line posts against an expense account).
    """
    body = {"VendorRef": {"value": str(vendor_id)}, "Line": _account_lines(lines)}
    return await _run(client.create_entity("Bill", body))


@mcp.tool()
async def pay_bill(vendor_id: str, bill_id: str, amount: float, pay_account_id: str) -> Any:
    """Record a bill payment from a bank/credit-card account (``pay_account_id``)."""
    body = {
        "VendorRef": {"value": str(vendor_id)},
        "TotalAmt": amount,
        "PayType": "Check",
        "CheckPayment": {"BankAccountRef": {"value": str(pay_account_id)}},
        "Line": [
            {
                "Amount": amount,
                "LinkedTxn": [{"TxnId": str(bill_id), "TxnType": "Bill"}],
            }
        ],
    }
    return await _run(client.create_entity("BillPayment", body))


@mcp.tool()
async def list_expenses(limit: int = 25) -> Any:
    """List expenses / purchases (cash, card, or check), newest first."""
    return await _run(client.query(f"SELECT * FROM Purchase ORDERBY TxnDate DESC MAXRESULTS {limit}"))


@mcp.tool()
async def create_expense(
    payment_account_id: str,
    lines: list[dict[str, Any]],
    payment_type: str = "Cash",
    vendor_id: Optional[str] = None,
) -> Any:
    """Record an expense (Purchase) paid from ``payment_account_id``.

    ``payment_type`` is Cash, Check, or CreditCard. ``lines`` post against expense
    accounts: ``[{"account_id": "63", "amount": 45.0, "description": "..."}]``.
    """
    body = _compact(
        {
            "PaymentType": payment_type,
            "AccountRef": {"value": str(payment_account_id)},
            "EntityRef": {"value": str(vendor_id)} if vendor_id else None,
            "Line": _account_lines(lines),
        }
    )
    return await _run(client.create_entity("Purchase", body))


# ====================================================================== #
# Estimates
# ====================================================================== #
@mcp.tool()
async def list_estimates(limit: int = 25) -> Any:
    """List estimates / quotes, newest first."""
    return await _run(client.query(f"SELECT * FROM Estimate ORDERBY TxnDate DESC MAXRESULTS {limit}"))


@mcp.tool()
async def create_estimate(customer_id: str, lines: list[dict[str, Any]]) -> Any:
    """Create an estimate for a customer. ``lines`` same shape as ``create_invoice``."""
    body = {"CustomerRef": {"value": str(customer_id)}, "Line": _sales_lines(lines)}
    return await _run(client.create_entity("Estimate", body))


# ====================================================================== #
# Accounts (chart of accounts)
# ====================================================================== #
@mcp.tool()
async def list_accounts(limit: int = 100) -> Any:
    """List the chart of accounts."""
    return await _run(client.query(f"SELECT * FROM Account ORDERBY Name MAXRESULTS {limit}"))


@mcp.tool()
async def get_account(account_id: str) -> Any:
    """Read a single account by id."""
    return await _run(client.get_entity("Account", account_id))


@mcp.tool()
async def create_account(
    name: str,
    account_type: str,
    account_sub_type: Optional[str] = None,
) -> Any:
    """Create a ledger account. ``account_type`` e.g. Bank, Expense, Income, CreditCard."""
    body = _compact(
        {
            "Name": name,
            "AccountType": account_type,
            "AccountSubType": account_sub_type,
        }
    )
    return await _run(client.create_entity("Account", body))


# ====================================================================== #
# Reports
# ====================================================================== #
@mcp.tool()
async def report_profit_and_loss(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    summarize_by: Optional[str] = None,
) -> Any:
    """Profit & Loss report. Dates are YYYY-MM-DD; ``summarize_by`` e.g. Month/Quarter."""
    params = _compact({"start_date": start_date, "end_date": end_date,
                       "summarize_column_by": summarize_by})
    return await _run(client.report("ProfitAndLoss", params))


@mcp.tool()
async def report_balance_sheet(as_of: Optional[str] = None) -> Any:
    """Balance Sheet as of a date (YYYY-MM-DD; defaults to today)."""
    params = _compact({"end_date": as_of})
    return await _run(client.report("BalanceSheet", params))


@mcp.tool()
async def report_cash_flow(
    start_date: Optional[str] = None, end_date: Optional[str] = None
) -> Any:
    """Statement of Cash Flows for a date range."""
    params = _compact({"start_date": start_date, "end_date": end_date})
    return await _run(client.report("CashFlow", params))


@mcp.tool()
async def report_trial_balance(
    start_date: Optional[str] = None, end_date: Optional[str] = None
) -> Any:
    """Trial Balance report for a date range."""
    params = _compact({"start_date": start_date, "end_date": end_date})
    return await _run(client.report("TrialBalance", params))


@mcp.tool()
async def report_ar_aging() -> Any:
    """Accounts Receivable aging summary (who owes you, by age bucket)."""
    return await _run(client.report("AgedReceivables"))


@mcp.tool()
async def report_ap_aging() -> Any:
    """Accounts Payable aging summary (what you owe vendors, by age bucket)."""
    return await _run(client.report("AgedPayables"))


@mcp.tool()
async def report_general(report_name: str, params: Optional[dict[str, Any]] = None) -> Any:
    """Run any QBO report by name (e.g. 'GeneralLedger') with custom query params."""
    return await _run(client.report(report_name, params or {}))


if __name__ == "__main__":
    # stdio transport (what Claude Desktop launches). For a remote HTTP server use:
    #   mcp.run(transport="streamable-http")
    mcp.run()

"""Dashboard data aggregation.

Turns several QuickBooks API calls into the single payload the React dashboard
consumes. Falls back to :mod:`app.demo` when QBO isn't connected (and demo
fallback is enabled) so the UI always renders.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from . import demo
from .config import settings
from .parsing import parse_ar_aging, parse_monthly_trend, parse_profit_and_loss
from .qbo_client import NotConnectedError, QuickBooksClient


def _year_range() -> tuple[str, str]:
    today = date.today()
    return f"{today.year}-01-01", today.isoformat()


def _invoice_status(balance: float, due_date: str | None) -> str:
    if balance <= 0:
        return "Paid"
    if due_date:
        try:
            if datetime.strptime(due_date, "%Y-%m-%d").date() < date.today():
                return "Overdue"
        except ValueError:
            pass
    return "Open"


def _map_customer(c: dict[str, Any]) -> dict[str, Any]:
    email = c.get("PrimaryEmailAddr") or {}
    phone = c.get("PrimaryPhone") or {}
    meta = c.get("MetaData") or {}
    return {
        "id": c.get("Id"),
        "name": c.get("DisplayName"),
        "email": email.get("Address"),
        "phone": phone.get("FreeFormNumber"),
        "balance": float(c.get("Balance", 0) or 0),
        "total_billed": None,
        "since": (meta.get("CreateTime") or "")[:10] or None,
    }


def _map_expense(p: dict[str, Any]) -> dict[str, Any]:
    lines = p.get("Line") or [{}]
    detail = lines[0].get("AccountBasedExpenseLineDetail", {}) if lines else {}
    account_ref = detail.get("AccountRef") or {}
    entity = p.get("EntityRef") or {}
    pay_account = p.get("AccountRef") or {}
    return {
        "id": p.get("Id"),
        "date": p.get("TxnDate"),
        "vendor": entity.get("name"),
        "category": account_ref.get("name"),
        "account": pay_account.get("name"),
        "amount": float(p.get("TotalAmt", 0) or 0),
        "payment_type": p.get("PaymentType"),
    }


def _map_invoice(inv: dict[str, Any]) -> dict[str, Any]:
    balance = float(inv.get("Balance", 0) or 0)
    due = inv.get("DueDate")
    customer = inv.get("CustomerRef", {})
    return {
        "id": inv.get("Id"),
        "number": inv.get("DocNumber") or inv.get("Id"),
        "customer": customer.get("name") if isinstance(customer, dict) else None,
        "date": inv.get("TxnDate"),
        "due_date": due,
        "total": float(inv.get("TotalAmt", 0) or 0),
        "balance": balance,
        "status": _invoice_status(balance, due),
    }


async def get_dashboard(client: QuickBooksClient) -> dict[str, Any]:
    """Assemble the full dashboard payload, or demo data if not connected."""
    if not client.is_connected():
        if settings.demo_fallback:
            return demo.dashboard()
        raise NotConnectedError("QuickBooks is not connected.")

    start, end = _year_range()

    # --- Company name -------------------------------------------------- #
    company_name = None
    try:
        info = await client.company_info()
        company_name = info.get("CompanyName")
    except Exception:
        pass

    # --- Profit & Loss (totals + monthly trend from one report) -------- #
    kpis = {"income": 0.0, "expenses": 0.0, "net_income": 0.0,
            "open_invoices_count": 0, "open_invoices_total": 0.0}
    pl_trend: list[dict[str, Any]] = []
    income_breakdown: list[dict[str, Any]] = []
    expense_breakdown: list[dict[str, Any]] = []
    try:
        pl = await client.report(
            "ProfitAndLoss",
            {"start_date": start, "end_date": end, "summarize_column_by": "Month"},
        )
        totals = parse_profit_and_loss(pl)
        kpis["income"] = totals["income"]
        kpis["expenses"] = totals["expenses"]
        kpis["net_income"] = totals["net_income"]
        income_breakdown = totals["income_breakdown"]
        expense_breakdown = totals["expense_breakdown"]
        pl_trend = parse_monthly_trend(pl)
    except Exception:
        pass

    # --- Recent invoices + open A/R ------------------------------------ #
    recent_invoices: list[dict[str, Any]] = []
    try:
        rows = await client.query("SELECT * FROM Invoice ORDERBY TxnDate DESC MAXRESULTS 15")
        recent_invoices = [_map_invoice(r) for r in rows]
        open_inv = [i for i in recent_invoices if i["balance"] > 0]
        kpis["open_invoices_count"] = len(open_inv)
        kpis["open_invoices_total"] = round(sum(i["balance"] for i in open_inv), 2)
    except Exception:
        pass

    # --- A/R aging ----------------------------------------------------- #
    ar_aging: list[dict[str, Any]] = []
    try:
        aging = await client.report("AgedReceivables")
        ar_aging = parse_ar_aging(aging)
    except Exception:
        pass

    return {
        "connected": True,
        "demo": False,
        "environment": settings.environment,
        "company": {"name": company_name or "Your Company", "realm_id": client.realm_id()},
        "kpis": kpis,
        "pl_trend": pl_trend,
        "income_breakdown": income_breakdown[:8],
        "expense_breakdown": expense_breakdown[:8],
        "recent_invoices": recent_invoices[:10],
        "ar_aging": ar_aging,
    }


async def get_invoices(client: QuickBooksClient) -> list[dict[str, Any]]:
    if not client.is_connected():
        if settings.demo_fallback:
            return demo.invoices()
        raise NotConnectedError("QuickBooks is not connected.")
    rows = await client.query("SELECT * FROM Invoice ORDERBY TxnDate DESC MAXRESULTS 50")
    return [_map_invoice(r) for r in rows]


async def get_customers(client: QuickBooksClient) -> list[dict[str, Any]]:
    if not client.is_connected():
        if settings.demo_fallback:
            return demo.customers()
        raise NotConnectedError("QuickBooks is not connected.")
    rows = await client.query("SELECT * FROM Customer ORDERBY DisplayName MAXRESULTS 100")
    return [_map_customer(r) for r in rows]


async def get_expenses(client: QuickBooksClient) -> dict[str, Any]:
    if not client.is_connected():
        if settings.demo_fallback:
            return demo.expenses()
        raise NotConnectedError("QuickBooks is not connected.")
    rows = await client.query("SELECT * FROM Purchase ORDERBY TxnDate DESC MAXRESULTS 50")
    txns = [_map_expense(r) for r in rows]
    by_category: list[dict[str, Any]] = []
    try:
        start, end = _year_range()
        pl = await client.report("ProfitAndLoss", {"start_date": start, "end_date": end})
        by_category = parse_profit_and_loss(pl)["expense_breakdown"]
    except Exception:
        pass
    return {
        "transactions": txns,
        "by_category": by_category[:8],
        "total": round(sum(t["amount"] for t in txns), 2),
    }


async def get_reports_summary(client: QuickBooksClient) -> dict[str, Any]:
    if not client.is_connected():
        if settings.demo_fallback:
            return demo.reports_summary()
        raise NotConnectedError("QuickBooks is not connected.")

    start, end = _year_range()
    pl_trend: list[dict[str, Any]] = []
    income_breakdown: list[dict[str, Any]] = []
    expense_breakdown: list[dict[str, Any]] = []
    pl_totals = {"income": 0.0, "expenses": 0.0, "net_income": 0.0}
    try:
        pl = await client.report(
            "ProfitAndLoss",
            {"start_date": start, "end_date": end, "summarize_column_by": "Month"},
        )
        totals = parse_profit_and_loss(pl)
        pl_totals = {
            "income": totals["income"],
            "expenses": totals["expenses"],
            "net_income": totals["net_income"],
        }
        income_breakdown = totals["income_breakdown"]
        expense_breakdown = totals["expense_breakdown"]
        pl_trend = parse_monthly_trend(pl)
    except Exception:
        pass

    balance_sheet = {
        "assets": 0.0, "liabilities": 0.0, "equity": 0.0,
        "asset_breakdown": [], "liability_breakdown": [],
    }
    return {
        "connected": True,
        "demo": False,
        "pl_trend": pl_trend,
        "income_breakdown": income_breakdown[:8],
        "expense_breakdown": expense_breakdown[:8],
        "profit_and_loss": pl_totals,
        "balance_sheet": balance_sheet,
    }

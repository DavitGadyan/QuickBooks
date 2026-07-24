"""Sample dashboard data.

Used when QuickBooks isn't connected (and ``QBO_DEMO_FALLBACK`` is on) so the UI
always has something meaningful to render. The numbers loosely resemble Intuit's
sandbox "Sandbox Company_US_1" so the demo feels realistic.
"""

from __future__ import annotations

from typing import Any

_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
_INCOME = [4200, 5100, 4800, 6300, 5900, 7250]
_EXPENSES = [3100, 2800, 3600, 3300, 4100, 3900]

PL_TREND: list[dict[str, Any]] = [
    {
        "month": m,
        "income": inc,
        "expenses": exp,
        "net": inc - exp,
    }
    for m, inc, exp in zip(_MONTHS, _INCOME, _EXPENSES)
]

EXPENSE_BREAKDOWN: list[dict[str, Any]] = [
    {"name": "Job Materials", "amount": 6200.0},
    {"name": "Subcontractors", "amount": 4100.0},
    {"name": "Rent or Lease", "amount": 2400.0},
    {"name": "Utilities", "amount": 1350.0},
    {"name": "Insurance", "amount": 980.0},
    {"name": "Fuel", "amount": 620.0},
    {"name": "Office Supplies", "amount": 350.0},
]

INCOME_BREAKDOWN: list[dict[str, Any]] = [
    {"name": "Landscaping Services", "amount": 18500.0},
    {"name": "Pest Control Services", "amount": 7100.0},
    {"name": "Installation", "amount": 5350.0},
    {"name": "Design", "amount": 2600.0},
]

RECENT_INVOICES: list[dict[str, Any]] = [
    {"id": "1037", "number": "1037", "customer": "Amy's Bird Sanctuary",
     "date": "2026-07-18", "due_date": "2026-08-17", "total": 459.0, "balance": 459.0, "status": "Open"},
    {"id": "1036", "number": "1036", "customer": "Bill's Windsurf Shop",
     "date": "2026-07-15", "due_date": "2026-08-14", "total": 175.0, "balance": 0.0, "status": "Paid"},
    {"id": "1035", "number": "1035", "customer": "Cool Cars",
     "date": "2026-07-12", "due_date": "2026-07-27", "total": 2369.5, "balance": 2369.5, "status": "Open"},
    {"id": "1034", "number": "1034", "customer": "Diego Rodriguez",
     "date": "2026-07-05", "due_date": "2026-07-20", "total": 812.0, "balance": 812.0, "status": "Overdue"},
    {"id": "1033", "number": "1033", "customer": "Dylan Sollfrank",
     "date": "2026-07-01", "due_date": "2026-07-31", "total": 337.5, "balance": 0.0, "status": "Paid"},
    {"id": "1032", "number": "1032", "customer": "Freeman Sporting Goods",
     "date": "2026-06-28", "due_date": "2026-07-13", "total": 1650.0, "balance": 1650.0, "status": "Overdue"},
]

AR_AGING: list[dict[str, Any]] = [
    {"bucket": "Current", "amount": 2828.5},
    {"bucket": "1 - 30", "amount": 1804.0},
    {"bucket": "31 - 60", "amount": 2462.0},
    {"bucket": "61 - 90", "amount": 610.0},
    {"bucket": "91 and over", "amount": 0.0},
]


# A longer invoice list for the dedicated Invoices page.
ALL_INVOICES: list[dict[str, Any]] = RECENT_INVOICES + [
    {"id": "1031", "number": "1031", "customer": "Geeta Kalapatapu",
     "date": "2026-06-22", "due_date": "2026-07-22", "total": 629.1, "balance": 0.0, "status": "Paid"},
    {"id": "1030", "number": "1030", "customer": "Jeff's Jalopies",
     "date": "2026-06-18", "due_date": "2026-07-03", "total": 415.0, "balance": 415.0, "status": "Overdue"},
    {"id": "1029", "number": "1029", "customer": "Kookies by Kathy",
     "date": "2026-06-14", "due_date": "2026-07-14", "total": 75.0, "balance": 75.0, "status": "Open"},
    {"id": "1028", "number": "1028", "customer": "Mark Cho",
     "date": "2026-06-10", "due_date": "2026-06-25", "total": 314.28, "balance": 0.0, "status": "Paid"},
    {"id": "1027", "number": "1027", "customer": "Paulsen Medical Supplies",
     "date": "2026-06-05", "due_date": "2026-07-05", "total": 954.75, "balance": 954.75, "status": "Open"},
    {"id": "1026", "number": "1026", "customer": "Rago Travel Agency",
     "date": "2026-06-01", "due_date": "2026-06-16", "total": 250.0, "balance": 0.0, "status": "Paid"},
]

CUSTOMERS: list[dict[str, Any]] = [
    {"id": "1", "name": "Amy's Bird Sanctuary", "email": "Birds@Intuit.com",
     "phone": "(650) 555-3311", "balance": 459.0, "total_billed": 3240.0, "since": "2024-02-11"},
    {"id": "2", "name": "Bill's Windsurf Shop", "email": "Surf@Intuit.com",
     "phone": "(415) 444-6538", "balance": 0.0, "total_billed": 2110.0, "since": "2023-11-03"},
    {"id": "3", "name": "Cool Cars", "email": "cool_cars@intuit.com",
     "phone": "(415) 555-9933", "balance": 2369.5, "total_billed": 8940.5, "since": "2023-08-19"},
    {"id": "4", "name": "Diego Rodriguez", "email": "Diego@Rodriguez.com",
     "phone": "(650) 555-4477", "balance": 812.0, "total_billed": 4120.0, "since": "2024-05-27"},
    {"id": "5", "name": "Dylan Sollfrank", "email": "Dylan@example.com",
     "phone": "(415) 555-1212", "balance": 0.0, "total_billed": 1687.5, "since": "2024-09-14"},
    {"id": "6", "name": "Freeman Sporting Goods", "email": "Sporting_Goods@Intuit.com",
     "phone": "(650) 555-0192", "balance": 1650.0, "total_billed": 9330.0, "since": "2023-06-30"},
    {"id": "7", "name": "Geeta Kalapatapu", "email": "Geeta@example.com",
     "phone": "(415) 555-8420", "balance": 0.0, "total_billed": 2295.6, "since": "2024-01-22"},
    {"id": "8", "name": "Jeff's Jalopies", "email": "Jeff@Jalopies.com",
     "phone": "(650) 555-8899", "balance": 415.0, "total_billed": 1980.0, "since": "2024-07-08"},
    {"id": "9", "name": "Kookies by Kathy", "email": "Kathy@Kookies.com",
     "phone": "(415) 555-7766", "balance": 75.0, "total_billed": 640.0, "since": "2025-01-30"},
    {"id": "10", "name": "Paulsen Medical Supplies", "email": "Paulsen@Medical.com",
     "phone": "(650) 555-2001", "balance": 954.75, "total_billed": 5410.75, "since": "2023-12-12"},
]

EXPENSES: list[dict[str, Any]] = [
    {"id": "e1", "date": "2026-07-20", "vendor": "Hicks Hardware", "category": "Job Materials",
     "account": "Checking", "amount": 415.0, "payment_type": "Check"},
    {"id": "e2", "date": "2026-07-18", "vendor": "Tania's Nursery", "category": "Job Materials",
     "account": "Mastercard", "amount": 289.5, "payment_type": "CreditCard"},
    {"id": "e3", "date": "2026-07-15", "vendor": "Tim Philip Masonry", "category": "Subcontractors",
     "account": "Checking", "amount": 1250.0, "payment_type": "Check"},
    {"id": "e4", "date": "2026-07-12", "vendor": "PG&E", "category": "Utilities",
     "account": "Checking", "amount": 172.35, "payment_type": "Cash"},
    {"id": "e5", "date": "2026-07-09", "vendor": "Chin's Gas and Oil", "category": "Fuel",
     "account": "Mastercard", "amount": 96.4, "payment_type": "CreditCard"},
    {"id": "e6", "date": "2026-07-05", "vendor": "Cal Telephone", "category": "Utilities",
     "account": "Checking", "amount": 74.36, "payment_type": "Cash"},
    {"id": "e7", "date": "2026-07-02", "vendor": "Books by Bessie", "category": "Office Supplies",
     "account": "Mastercard", "amount": 55.0, "payment_type": "CreditCard"},
    {"id": "e8", "date": "2026-06-28", "vendor": "Norton Lumber and Building", "category": "Job Materials",
     "account": "Checking", "amount": 638.2, "payment_type": "Check"},
    {"id": "e9", "date": "2026-06-24", "vendor": "Lee Advertising", "category": "Advertising",
     "account": "Mastercard", "amount": 320.0, "payment_type": "CreditCard"},
    {"id": "e10", "date": "2026-06-20", "vendor": "Robertson & Associates", "category": "Legal & Professional",
     "account": "Checking", "amount": 450.0, "payment_type": "Check"},
]

# Balance-sheet summary for the Reports page.
BALANCE_SHEET: dict[str, Any] = {
    "assets": 58420.0,
    "liabilities": 19260.0,
    "equity": 39160.0,
    "asset_breakdown": [
        {"name": "Checking", "amount": 24310.0},
        {"name": "Savings", "amount": 18500.0},
        {"name": "Accounts Receivable", "amount": 7704.5},
        {"name": "Undeposited Funds", "amount": 2405.5},
        {"name": "Inventory", "amount": 5500.0},
    ],
    "liability_breakdown": [
        {"name": "Accounts Payable", "amount": 6420.0},
        {"name": "Mastercard", "amount": 2840.0},
        {"name": "Loan Payable", "amount": 10000.0},
    ],
}


def dashboard() -> dict[str, Any]:
    total_income = sum(m["income"] for m in PL_TREND)
    total_expenses = sum(m["expenses"] for m in PL_TREND)
    open_invoices = [i for i in RECENT_INVOICES if i["balance"] > 0]
    return {
        "connected": False,
        "demo": True,
        "environment": "demo",
        "company": {"name": "Sandbox Company (demo data)"},
        "kpis": {
            "income": round(total_income, 2),
            "expenses": round(total_expenses, 2),
            "net_income": round(total_income - total_expenses, 2),
            "open_invoices_count": len(open_invoices),
            "open_invoices_total": round(sum(i["balance"] for i in open_invoices), 2),
        },
        "pl_trend": PL_TREND,
        "income_breakdown": INCOME_BREAKDOWN,
        "expense_breakdown": EXPENSE_BREAKDOWN,
        "recent_invoices": RECENT_INVOICES,
        "ar_aging": AR_AGING,
    }


def invoices() -> list[dict[str, Any]]:
    return ALL_INVOICES


def customers() -> list[dict[str, Any]]:
    return CUSTOMERS


def expenses() -> dict[str, Any]:
    return {
        "transactions": EXPENSES,
        "by_category": EXPENSE_BREAKDOWN,
        "total": round(sum(e["amount"] for e in EXPENSES), 2),
    }


def reports_summary() -> dict[str, Any]:
    total_income = sum(m["income"] for m in PL_TREND)
    total_expenses = sum(m["expenses"] for m in PL_TREND)
    return {
        "connected": False,
        "demo": True,
        "pl_trend": PL_TREND,
        "income_breakdown": INCOME_BREAKDOWN,
        "expense_breakdown": EXPENSE_BREAKDOWN,
        "profit_and_loss": {
            "income": round(total_income, 2),
            "expenses": round(total_expenses, 2),
            "net_income": round(total_income - total_expenses, 2),
        },
        "balance_sheet": BALANCE_SHEET,
    }

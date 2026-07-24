"""Parsers for QuickBooks report JSON.

QBO report payloads are deeply nested (Header / Columns / Rows, where each Row is
either a ``Section`` with a ``Summary`` or a leaf ``Data`` row). These helpers
flatten the parts we need for the dashboard. Everything is defensive: malformed
or empty reports degrade to zeros / empty lists rather than raising.
"""

from __future__ import annotations

from typing import Any


def _to_float(value: Any) -> float:
    try:
        if value in (None, ""):
            return 0.0
        return float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def _rows(node: Any) -> list[dict[str, Any]]:
    """Return the list of child rows under a Report or a Section node."""
    if not isinstance(node, dict):
        return []
    rows = node.get("Rows", {})
    if isinstance(rows, dict):
        row = rows.get("Row", [])
        return row if isinstance(row, list) else [row]
    return []


def _summary_total(section: dict[str, Any]) -> float:
    """Last money cell of a section's Summary row = its total."""
    summary = section.get("Summary", {})
    col_data = summary.get("ColData", []) if isinstance(summary, dict) else []
    if not col_data:
        return 0.0
    return _to_float(col_data[-1].get("value"))


def _leaf_items(section: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten a section's leaf Data rows into ``{name, amount}`` items."""
    items: list[dict[str, Any]] = []
    for row in _rows(section):
        if not isinstance(row, dict):
            continue
        if row.get("type") == "Data":
            col = row.get("ColData", [])
            if col:
                name = col[0].get("value") or "Uncategorized"
                amount = _to_float(col[-1].get("value")) if len(col) > 1 else 0.0
                if amount:
                    items.append({"name": name, "amount": amount})
        elif row.get("type") == "Section":
            # Nested subsection — recurse and use its summary if it has no leaves.
            nested = _leaf_items(row)
            if nested:
                items.extend(nested)
            else:
                header = row.get("Header", {}).get("ColData", [{}])
                name = header[0].get("value") if header else None
                total = _summary_total(row)
                if name and total:
                    items.append({"name": name, "amount": total})
    return items


def _find_sections_by_group(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Map ``group`` -> section node for the top-level P&L sections."""
    found: dict[str, dict[str, Any]] = {}

    def walk(node: dict[str, Any]) -> None:
        for row in _rows(node):
            if not isinstance(row, dict):
                continue
            group = row.get("group")
            if group and group not in found:
                found[group] = row
            if row.get("type") == "Section":
                walk(row)

    walk(report)
    return found


def parse_profit_and_loss(report: dict[str, Any]) -> dict[str, Any]:
    """Extract income/expense/net totals and category breakdowns from a P&L report."""
    result = {
        "income": 0.0,
        "expenses": 0.0,
        "net_income": 0.0,
        "income_breakdown": [],
        "expense_breakdown": [],
    }
    if not isinstance(report, dict):
        return result
    try:
        sections = _find_sections_by_group(report)
        if "Income" in sections:
            result["income"] = _summary_total(sections["Income"])
            result["income_breakdown"] = _leaf_items(sections["Income"])
        if "Expenses" in sections:
            result["expenses"] = _summary_total(sections["Expenses"])
            result["expense_breakdown"] = _leaf_items(sections["Expenses"])
        if "NetIncome" in sections:
            result["net_income"] = _summary_total(sections["NetIncome"])
        else:
            result["net_income"] = round(result["income"] - result["expenses"], 2)
        # Sort breakdowns by size, biggest first.
        result["income_breakdown"].sort(key=lambda x: x["amount"], reverse=True)
        result["expense_breakdown"].sort(key=lambda x: x["amount"], reverse=True)
    except Exception:
        # Never let a report-shape surprise take down the dashboard.
        pass
    return result


def parse_monthly_trend(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract a per-month income/expenses/net series from a P&L summarized by Month.

    Reads the month column headers, then the Income and Expenses section summary
    cells across those columns.
    """
    series: list[dict[str, Any]] = []
    if not isinstance(report, dict):
        return series
    try:
        columns = report.get("Columns", {}).get("Column", [])
        if isinstance(columns, dict):
            columns = [columns]
        # Column 0 is the account label; the rest are month/total money columns.
        month_titles = [c.get("ColTitle", "") for c in columns]

        sections = _find_sections_by_group(report)
        income_cells = _summary_cells(sections.get("Income"))
        expense_cells = _summary_cells(sections.get("Expenses"))

        # Skip index 0 (label col) and drop a trailing "Total" column if present.
        for idx in range(1, len(month_titles)):
            title = month_titles[idx]
            if title.lower() == "total":
                continue
            income = income_cells[idx] if idx < len(income_cells) else 0.0
            expenses = expense_cells[idx] if idx < len(expense_cells) else 0.0
            series.append(
                {
                    "month": title,
                    "income": round(income, 2),
                    "expenses": round(expenses, 2),
                    "net": round(income - expenses, 2),
                }
            )
    except Exception:
        pass
    return series


def _summary_cells(section: dict[str, Any] | None) -> list[float]:
    if not section:
        return []
    summary = section.get("Summary", {})
    col_data = summary.get("ColData", []) if isinstance(summary, dict) else []
    return [_to_float(c.get("value")) for c in col_data]


def parse_ar_aging(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract aging buckets (Current, 1-30, 31-60, ...) with totals from AR aging."""
    buckets: list[dict[str, Any]] = []
    if not isinstance(report, dict):
        return buckets
    try:
        columns = report.get("Columns", {}).get("Column", [])
        if isinstance(columns, dict):
            columns = [columns]
        titles = [c.get("ColTitle", "") for c in columns]

        # Find the TOTAL summary row (grand totals per bucket).
        totals_row = None
        for row in _rows(report):
            if isinstance(row, dict) and row.get("Summary"):
                totals_row = row.get("Summary", {}).get("ColData", [])
        if not totals_row:
            return buckets
        for idx in range(1, len(titles)):
            title = titles[idx]
            if title.lower() == "total":
                continue
            amount = _to_float(totals_row[idx].get("value")) if idx < len(totals_row) else 0.0
            buckets.append({"bucket": title or f"Col {idx}", "amount": round(amount, 2)})
    except Exception:
        pass
    return buckets

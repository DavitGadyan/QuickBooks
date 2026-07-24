import { useState } from "react";
import type { Invoice } from "../types";
import { api, formatCurrency, formatCurrencyExact } from "../api";
import { useAsync } from "../useAsync";
import { KpiCard } from "../components/KpiCard";

const FILTERS = ["All", "Open", "Overdue", "Paid"] as const;
type Filter = (typeof FILTERS)[number];

export function InvoicesPage() {
  const { data, error } = useAsync<Invoice[]>(api.invoices);
  const [filter, setFilter] = useState<Filter>("All");

  if (error) return <div className="center-muted">Couldn’t load invoices: {error}</div>;
  if (!data) return <div className="center-muted">Loading invoices…</div>;

  const openTotal = data.filter((i) => i.balance > 0).reduce((s, i) => s + i.balance, 0);
  const overdue = data.filter((i) => i.status === "Overdue");
  const paid = data.filter((i) => i.status === "Paid");
  const rows = filter === "All" ? data : data.filter((i) => i.status === filter);

  return (
    <>
      <div className="grid kpi-row">
        <KpiCard label="Total invoices" value={String(data.length)} accent="net" foot="This period" />
        <KpiCard label="Open balance" value={formatCurrency(openTotal)} accent="open" foot={`${data.filter((i) => i.balance > 0).length} unpaid`} />
        <KpiCard label="Overdue" value={String(overdue.length)} accent="expense" foot={formatCurrency(overdue.reduce((s, i) => s + i.balance, 0))} footClass="neg" />
        <KpiCard label="Paid" value={String(paid.length)} accent="income" foot="Settled invoices" />
      </div>

      <div className="card section-gap">
        <div className="card-head-row">
          <div>
            <h2>All invoices</h2>
            <div className="card-sub" style={{ marginBottom: 0 }}>Filter by status</div>
          </div>
          <div className="filter-tabs">
            {FILTERS.map((f) => (
              <button
                key={f}
                className={`filter-tab${filter === f ? " active" : ""}`}
                onClick={() => setFilter(f)}
              >
                {f}
              </button>
            ))}
          </div>
        </div>

        <table className="table">
          <thead>
            <tr>
              <th>#</th>
              <th>Customer</th>
              <th>Date</th>
              <th>Due</th>
              <th className="num">Total</th>
              <th className="num">Balance</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((inv) => (
              <tr key={inv.id}>
                <td>{inv.number}</td>
                <td>{inv.customer || "—"}</td>
                <td>{inv.date || "—"}</td>
                <td>{inv.due_date || "—"}</td>
                <td className="num">{formatCurrencyExact(inv.total)}</td>
                <td className="num">{formatCurrencyExact(inv.balance)}</td>
                <td><span className={`pill pill-${inv.status}`}>{inv.status}</span></td>
              </tr>
            ))}
            {!rows.length && (
              <tr><td colSpan={7} className="center-muted">No {filter.toLowerCase()} invoices.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}

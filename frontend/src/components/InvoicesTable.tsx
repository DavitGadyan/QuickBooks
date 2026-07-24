import type { Invoice } from "../types";
import { formatCurrencyExact } from "../api";

export function InvoicesTable({ invoices }: { invoices: Invoice[] }) {
  if (!invoices.length) {
    return <div className="center-muted">No recent invoices.</div>;
  }
  return (
    <table className="table">
      <thead>
        <tr>
          <th>#</th>
          <th>Customer</th>
          <th>Date</th>
          <th className="num">Total</th>
          <th className="num">Balance</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {invoices.map((inv) => (
          <tr key={inv.id}>
            <td>{inv.number}</td>
            <td>{inv.customer || "—"}</td>
            <td>{inv.date || "—"}</td>
            <td className="num">{formatCurrencyExact(inv.total)}</td>
            <td className="num">{formatCurrencyExact(inv.balance)}</td>
            <td>
              <span className={`pill pill-${inv.status}`}>{inv.status}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

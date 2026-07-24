import type { ExpensesPayload } from "../types";
import { api, formatCurrency, formatCurrencyExact } from "../api";
import { useAsync } from "../useAsync";
import { KpiCard } from "../components/KpiCard";
import { ExpenseBreakdown } from "../components/ExpenseBreakdown";

export function ExpensesPage() {
  const { data, error } = useAsync<ExpensesPayload>(api.expenses);

  if (error) return <div className="center-muted">Couldn’t load expenses: {error}</div>;
  if (!data) return <div className="center-muted">Loading expenses…</div>;

  const topCategory = data.by_category[0];

  return (
    <>
      <div className="grid kpi-row">
        <KpiCard label="Transactions" value={String(data.transactions.length)} accent="net" foot="Recent expenses" />
        <KpiCard label="Total spent" value={formatCurrency(data.total)} accent="expense" foot="Across all categories" />
        <KpiCard label="Categories" value={String(data.by_category.length)} accent="open" foot="Expense accounts" />
        <KpiCard label="Top category" value={topCategory ? topCategory.name : "—"} accent="income" foot={topCategory ? formatCurrency(topCategory.amount) : ""} />
      </div>

      <div className="grid two-col section-gap">
        <div className="card">
          <h2>Expense transactions</h2>
          <div className="card-sub">Most recent purchases and bills</div>
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Vendor</th>
                <th>Category</th>
                <th>Paid via</th>
                <th className="num">Amount</th>
              </tr>
            </thead>
            <tbody>
              {data.transactions.map((t) => (
                <tr key={t.id}>
                  <td>{t.date}</td>
                  <td>{t.vendor || "—"}</td>
                  <td>{t.category || "—"}</td>
                  <td>{t.payment_type || t.account || "—"}</td>
                  <td className="num">{formatCurrencyExact(t.amount)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="card">
          <h2>By category</h2>
          <div className="card-sub">Where spend concentrates</div>
          <ExpenseBreakdown data={data.by_category} />
        </div>
      </div>
    </>
  );
}

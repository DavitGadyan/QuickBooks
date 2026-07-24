import type { Dashboard } from "../types";
import { api, formatCurrency, formatCurrencyExact } from "../api";
import { useAsync } from "../useAsync";
import { KpiCard } from "../components/KpiCard";
import { ProfitLossChart } from "../components/ProfitLossChart";
import { ExpenseBreakdown } from "../components/ExpenseBreakdown";
import { InvoicesTable } from "../components/InvoicesTable";
import { ArAgingCard } from "../components/ArAgingCard";

export function OverviewPage() {
  const { data, error } = useAsync<Dashboard>(api.dashboard);

  if (error) return <div className="center-muted">Couldn’t load dashboard: {error}</div>;
  if (!data) return <div className="center-muted">Loading your financials…</div>;

  const netPos = data.kpis.net_income >= 0;
  const margin = data.kpis.income > 0
    ? Math.round((data.kpis.net_income / data.kpis.income) * 100)
    : 0;

  return (
    <>
      <div className="grid kpi-row">
        <KpiCard label="Income (YTD)" value={formatCurrency(data.kpis.income)} accent="income" foot="Total revenue this year" />
        <KpiCard label="Expenses (YTD)" value={formatCurrency(data.kpis.expenses)} accent="expense" foot="Total spend this year" />
        <KpiCard label="Net Profit" value={formatCurrency(data.kpis.net_income)} accent="net" foot={`${margin}% margin`} footClass={netPos ? "pos" : "neg"} />
        <KpiCard label="Open Invoices" value={formatCurrencyExact(data.kpis.open_invoices_total)} accent="open" foot={`${data.kpis.open_invoices_count} awaiting payment`} />
      </div>

      <div className="grid two-col section-gap">
        <div className="card">
          <h2>Profit &amp; Loss</h2>
          <div className="card-sub">Monthly income vs. expenses, with net profit</div>
          <ProfitLossChart data={data.pl_trend} />
        </div>
        <div className="card">
          <h2>Where the money goes</h2>
          <div className="card-sub">Expenses by category</div>
          <ExpenseBreakdown data={data.expense_breakdown} />
        </div>
      </div>

      <div className="grid two-col section-gap">
        <div className="card">
          <h2>Recent invoices</h2>
          <div className="card-sub">Latest activity across customers</div>
          <InvoicesTable invoices={data.recent_invoices} />
        </div>
        <div className="card">
          <h2>A/R aging</h2>
          <div className="card-sub">Outstanding receivables by age</div>
          <ArAgingCard data={data.ar_aging} />
        </div>
      </div>
    </>
  );
}

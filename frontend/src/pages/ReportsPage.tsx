import type { ReportsSummary } from "../types";
import { api, formatCurrency } from "../api";
import { useAsync } from "../useAsync";
import { KpiCard } from "../components/KpiCard";
import { ProfitLossChart } from "../components/ProfitLossChart";
import { ExpenseBreakdown } from "../components/ExpenseBreakdown";

function BarList({ items, total }: { items: { name: string; amount: number }[]; total: number }) {
  const max = Math.max(1, ...items.map((i) => i.amount));
  return (
    <div className="bar-list">
      {items.map((i) => (
        <div className="bar-row" key={i.name}>
          <div className="bar-row-head">
            <span>{i.name}</span>
            <span className="num">{formatCurrency(i.amount)}</span>
          </div>
          <div className="bar-track">
            <div className="bar-fill" style={{ width: `${(i.amount / max) * 100}%` }} />
          </div>
        </div>
      ))}
      <div className="bar-total">
        <span>Total</span>
        <span className="num">{formatCurrency(total)}</span>
      </div>
    </div>
  );
}

export function ReportsPage() {
  const { data, error } = useAsync<ReportsSummary>(api.reportsSummary);

  if (error) return <div className="center-muted">Couldn’t load reports: {error}</div>;
  if (!data) return <div className="center-muted">Loading reports…</div>;

  const pl = data.profit_and_loss;
  const bs = data.balance_sheet;

  return (
    <>
      <div className="grid kpi-row">
        <KpiCard label="Income (YTD)" value={formatCurrency(pl.income)} accent="income" foot="Profit & loss" />
        <KpiCard label="Expenses (YTD)" value={formatCurrency(pl.expenses)} accent="expense" foot="Profit & loss" />
        <KpiCard label="Net Profit" value={formatCurrency(pl.net_income)} accent="net" foot="Bottom line" footClass={pl.net_income >= 0 ? "pos" : "neg"} />
        <KpiCard label="Total Assets" value={formatCurrency(bs.assets)} accent="open" foot="Balance sheet" />
      </div>

      <div className="card section-gap">
        <h2>Profit &amp; Loss trend</h2>
        <div className="card-sub">Monthly income vs. expenses with net profit</div>
        <ProfitLossChart data={data.pl_trend} />
      </div>

      <div className="grid two-col-even section-gap">
        <div className="card">
          <h2>Income by source</h2>
          <div className="card-sub">Revenue breakdown</div>
          <BarList items={data.income_breakdown} total={pl.income} />
        </div>
        <div className="card">
          <h2>Expenses by category</h2>
          <div className="card-sub">Spend breakdown</div>
          <ExpenseBreakdown data={data.expense_breakdown} />
        </div>
      </div>

      <div className="grid three-col section-gap">
        <div className="card bs-card">
          <div className="bs-label">Assets</div>
          <div className="bs-value pos">{formatCurrency(bs.assets)}</div>
          {bs.asset_breakdown.map((a) => (
            <div className="bs-line" key={a.name}>
              <span>{a.name}</span><span className="num">{formatCurrency(a.amount)}</span>
            </div>
          ))}
        </div>
        <div className="card bs-card">
          <div className="bs-label">Liabilities</div>
          <div className="bs-value neg">{formatCurrency(bs.liabilities)}</div>
          {bs.liability_breakdown.map((a) => (
            <div className="bs-line" key={a.name}>
              <span>{a.name}</span><span className="num">{formatCurrency(a.amount)}</span>
            </div>
          ))}
        </div>
        <div className="card bs-card">
          <div className="bs-label">Equity</div>
          <div className="bs-value">{formatCurrency(bs.equity)}</div>
          <div className="bs-note">Assets − Liabilities</div>
        </div>
      </div>
    </>
  );
}

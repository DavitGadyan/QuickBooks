import type { Customer } from "../types";
import { api, formatCurrency, formatCurrencyExact } from "../api";
import { useAsync } from "../useAsync";
import { KpiCard } from "../components/KpiCard";

function initials(name: string): string {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase())
    .join("");
}

export function CustomersPage() {
  const { data, error } = useAsync<Customer[]>(api.customers);

  if (error) return <div className="center-muted">Couldn’t load customers: {error}</div>;
  if (!data) return <div className="center-muted">Loading customers…</div>;

  const owing = data.filter((c) => c.balance > 0);
  const totalOwed = owing.reduce((s, c) => s + c.balance, 0);
  const totalBilled = data.reduce((s, c) => s + (c.total_billed || 0), 0);

  return (
    <>
      <div className="grid kpi-row">
        <KpiCard label="Customers" value={String(data.length)} accent="net" foot="Active accounts" />
        <KpiCard label="Owe you" value={String(owing.length)} accent="open" foot="With open balance" />
        <KpiCard label="Outstanding" value={formatCurrency(totalOwed)} accent="expense" foot="Total receivable" />
        <KpiCard label="Lifetime billed" value={formatCurrency(totalBilled)} accent="income" foot="All customers" />
      </div>

      <div className="grid card-grid section-gap">
        {data.map((c) => (
          <div className="card customer-card" key={c.id}>
            <div className="customer-head">
              <div className="avatar">{initials(c.name)}</div>
              <div className="customer-id">
                <div className="customer-name">{c.name}</div>
                <div className="customer-email">{c.email || "—"}</div>
              </div>
            </div>
            <div className="customer-meta">
              <div>
                <div className="meta-label">Open balance</div>
                <div className={`meta-value ${c.balance > 0 ? "neg" : "pos"}`}>
                  {formatCurrencyExact(c.balance)}
                </div>
              </div>
              <div>
                <div className="meta-label">Lifetime billed</div>
                <div className="meta-value">{formatCurrency(c.total_billed || 0)}</div>
              </div>
            </div>
            <div className="customer-foot">
              <span>{c.phone || ""}</span>
              {c.since && <span>Since {c.since}</span>}
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

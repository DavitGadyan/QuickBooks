import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import type { BreakdownItem } from "../types";
import { formatCurrency } from "../api";

const COLORS = [
  "#2ca01c", "#e8734a", "#2f6fed", "#a855f7", "#f2b705",
  "#0ea5a4", "#e05a7d", "#7c8c99",
];

export function ExpenseBreakdown({ data }: { data: BreakdownItem[] }) {
  if (!data.length) {
    return <div className="center-muted">No expense categories to show yet.</div>;
  }
  const total = data.reduce((s, d) => s + d.amount, 0);
  return (
    <>
      <div className="chart-box">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="amount"
              nameKey="name"
              cx="50%"
              cy="50%"
              innerRadius={62}
              outerRadius={100}
              paddingAngle={2}
            >
              {data.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(v: number, n: string) => [formatCurrency(v), n]}
              contentStyle={{
                borderRadius: 10,
                border: "1px solid rgba(128,128,128,0.2)",
                fontSize: 13,
              }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div className="legend-row">
        {data.slice(0, 6).map((d, i) => (
          <span key={d.name}>
            <span className="legend-dot" style={{ background: COLORS[i % COLORS.length] }} />
            {d.name} · {Math.round((d.amount / total) * 100)}%
          </span>
        ))}
      </div>
    </>
  );
}

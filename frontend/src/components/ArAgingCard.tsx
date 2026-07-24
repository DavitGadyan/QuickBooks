import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { AgingBucket } from "../types";
import { formatCurrency } from "../api";

const COLORS = ["#2ca01c", "#8bc34a", "#f2b705", "#e8734a", "#d64545"];

export function ArAgingCard({ data }: { data: AgingBucket[] }) {
  if (!data.length) {
    return <div className="center-muted">No receivables outstanding.</div>;
  }
  return (
    <div className="chart-box" style={{ height: 240 }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 8, right: 8, left: 4, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(128,128,128,0.15)" vertical={false} />
          <XAxis dataKey="bucket" tick={{ fontSize: 11.5 }} stroke="rgba(128,128,128,0.5)" />
          <YAxis
            tick={{ fontSize: 12 }}
            stroke="rgba(128,128,128,0.5)"
            tickFormatter={(v) => formatCurrency(v as number)}
            width={58}
          />
          <Tooltip
            formatter={(v: number) => [formatCurrency(v), "Owed"]}
            contentStyle={{
              borderRadius: 10,
              border: "1px solid rgba(128,128,128,0.2)",
              fontSize: 13,
            }}
          />
          <Bar dataKey="amount" radius={[4, 4, 0, 0]} maxBarSize={54}>
            {data.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

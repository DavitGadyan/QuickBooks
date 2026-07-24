import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { TrendPoint } from "../types";
import { formatCurrency } from "../api";

export function ProfitLossChart({ data }: { data: TrendPoint[] }) {
  if (!data.length) {
    return <div className="center-muted">No profit &amp; loss data for this period yet.</div>;
  }
  return (
    <>
      <div className="chart-box">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data} margin={{ top: 8, right: 8, left: 4, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(128,128,128,0.15)" vertical={false} />
            <XAxis dataKey="month" tick={{ fontSize: 12 }} stroke="rgba(128,128,128,0.5)" />
            <YAxis
              tick={{ fontSize: 12 }}
              stroke="rgba(128,128,128,0.5)"
              tickFormatter={(v) => formatCurrency(v as number)}
              width={64}
            />
            <Tooltip
              formatter={(v: number, name: string) => [formatCurrency(v), name]}
              contentStyle={{
                borderRadius: 10,
                border: "1px solid rgba(128,128,128,0.2)",
                fontSize: 13,
              }}
            />
            <Bar dataKey="income" name="Income" fill="#2ca01c" radius={[4, 4, 0, 0]} maxBarSize={26} />
            <Bar dataKey="expenses" name="Expenses" fill="#e8734a" radius={[4, 4, 0, 0]} maxBarSize={26} />
            <Line dataKey="net" name="Net profit" stroke="#2f6fed" strokeWidth={2.5} dot={{ r: 3 }} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
      <div className="legend-row">
        <span><span className="legend-dot" style={{ background: "#2ca01c" }} />Income</span>
        <span><span className="legend-dot" style={{ background: "#e8734a" }} />Expenses</span>
        <span><span className="legend-dot" style={{ background: "#2f6fed" }} />Net profit</span>
      </div>
    </>
  );
}

interface Props {
  label: string;
  value: string;
  foot?: string;
  accent: "income" | "expense" | "net" | "open";
  footClass?: "pos" | "neg";
}

export function KpiCard({ label, value, foot, accent, footClass }: Props) {
  return (
    <div className={`card kpi-accent-${accent}`}>
      <div className="kpi-label">{label}</div>
      <div className="kpi-value">{value}</div>
      {foot && <div className={`kpi-foot ${footClass ?? ""}`}>{foot}</div>}
    </div>
  );
}

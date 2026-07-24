import { NavLink } from "react-router-dom";

const NAV = [
  { to: "/", label: "Overview", icon: "🏠", end: true },
  { to: "/invoices", label: "Invoices", icon: "🧾" },
  { to: "/customers", label: "Customers", icon: "👥" },
  { to: "/expenses", label: "Expenses", icon: "💳" },
  { to: "/reports", label: "Reports", icon: "📊" },
  { to: "/tools", label: "MCP Tools", icon: "🔌" },
];

export function Sidebar({ environment, demo }: { environment: string; demo: boolean }) {
  const envLabel = demo ? "Demo data" : environment;
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-mark">qb</div>
        <div>
          <div className="sidebar-title">QuickBooks</div>
          <div className="sidebar-subtitle">MCP Dashboard</div>
        </div>
      </div>

      <nav className="sidebar-nav">
        {NAV.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}
          >
            <span className="nav-icon">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-foot">
        <span className={`badge badge-${demo ? "demo" : environment.toLowerCase()}`}>
          {envLabel}
        </span>
      </div>
    </aside>
  );
}

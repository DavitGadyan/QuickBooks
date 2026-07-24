import type { ReactNode } from "react";
import { useLocation } from "react-router-dom";
import type { Status } from "../types";
import { api } from "../api";
import { Sidebar } from "./Sidebar";

const TITLES: Record<string, { title: string; sub: string }> = {
  "/": { title: "Overview", sub: "Your business at a glance" },
  "/invoices": { title: "Invoices", sub: "Track what customers owe you" },
  "/customers": { title: "Customers", sub: "Everyone you bill" },
  "/expenses": { title: "Expenses", sub: "Where the money goes" },
  "/reports": { title: "Reports", sub: "Profit & loss and balance sheet" },
  "/tools": { title: "MCP Tools", sub: "What AI assistants can do here" },
};

interface Props {
  status: Status;
  demo: boolean;
  onDisconnect: () => void;
  children: ReactNode;
}

export function Layout({ status, demo, onDisconnect, children }: Props) {
  const { pathname } = useLocation();
  const meta = TITLES[pathname] ?? TITLES["/"];

  return (
    <div className="shell">
      <Sidebar environment={status.environment} demo={demo} />
      <main className="content">
        <header className="page-topbar">
          <div>
            <h1 className="page-title">{meta.title}</h1>
            <div className="page-sub">{meta.sub}</div>
          </div>
          <div className="topbar-actions">
            {status.connected ? (
              <>
                <span className="conn-dot" /> <span className="conn-label">Connected</span>
                <button className="btn" onClick={onDisconnect}>
                  Disconnect
                </button>
              </>
            ) : (
              <button className="btn btn-primary" onClick={() => api.login()}>
                Connect QuickBooks
              </button>
            )}
          </div>
        </header>

        {children}
      </main>
    </div>
  );
}

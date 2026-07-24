import { useEffect, useState } from "react";
import { Route, Routes } from "react-router-dom";
import type { Status } from "./types";
import { api } from "./api";
import { useCallbackParams } from "./useCallbackParams";
import { Layout } from "./layout/Layout";
import { ConnectScreen } from "./components/ConnectScreen";
import { OverviewPage } from "./pages/OverviewPage";
import { InvoicesPage } from "./pages/InvoicesPage";
import { CustomersPage } from "./pages/CustomersPage";
import { ExpensesPage } from "./pages/ExpensesPage";
import { ReportsPage } from "./pages/ReportsPage";
import { ToolsPage } from "./pages/ToolsPage";

export default function App() {
  const callback = useCallbackParams();
  const [status, setStatus] = useState<Status | null>(null);
  // Persist demo mode so refreshing / deep-linking keeps the dashboard visible.
  const [showDemo, setShowDemo] = useState(
    () => sessionStorage.getItem("qbo_demo") === "1"
  );
  const [error, setError] = useState<string | null>(callback.error);

  useEffect(() => {
    api.status().then(setStatus).catch((e) => setError(String(e.message || e)));
  }, []);

  function enterDemo() {
    sessionStorage.setItem("qbo_demo", "1");
    setShowDemo(true);
  }

  async function handleDisconnect() {
    await api.disconnect();
    sessionStorage.removeItem("qbo_demo");
    setShowDemo(false);
    setStatus(await api.status());
  }

  if (!status) {
    return (
      <div className="app-loading">
        <div className="center-muted">Loading…</div>
      </div>
    );
  }

  const active = status.connected || showDemo;
  if (!active) {
    return (
      <ConnectScreen
        status={status}
        error={error}
        onExploreDemo={enterDemo}
      />
    );
  }

  const demo = !status.connected && showDemo;

  return (
    <Layout status={status} demo={demo} onDisconnect={handleDisconnect}>
      <Routes>
        <Route path="/" element={<OverviewPage />} />
        <Route path="/invoices" element={<InvoicesPage />} />
        <Route path="/customers" element={<CustomersPage />} />
        <Route path="/expenses" element={<ExpensesPage />} />
        <Route path="/reports" element={<ReportsPage />} />
        <Route path="/tools" element={<ToolsPage />} />
        <Route path="*" element={<OverviewPage />} />
      </Routes>
    </Layout>
  );
}

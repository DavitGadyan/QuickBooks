import type { Status } from "../types";
import { api } from "../api";

interface Props {
  status: Status | null;
  error: string | null;
  onExploreDemo: () => void;
}

export function ConnectScreen({ status, error, onExploreDemo }: Props) {
  const missingCreds = status ? !status.has_credentials : false;

  return (
    <div className="connect-wrap">
      <div className="card connect-card">
        <div className="brand-mark">qb</div>
        <h1>Connect your QuickBooks</h1>
        <p>
          Authorize this app to read your QuickBooks Online company. Your financial
          dashboard and {status?.environment === "production" ? "production" : "sandbox"} MCP
          tools will light up instantly.
        </p>

        {error && <div className="hint">Connection error: {error}</div>}
        {missingCreds && (
          <div className="hint">
            No API keys found. Add <code>QBO_CLIENT_ID</code> and{" "}
            <code>QBO_CLIENT_SECRET</code> to <code>backend/.env</code>, then restart the
            backend.
          </div>
        )}

        <div className="connect-actions">
          <button
            className="btn btn-primary"
            onClick={() => api.login()}
            disabled={missingCreds}
          >
            Connect QuickBooks
          </button>
          <button className="btn" onClick={onExploreDemo}>
            Explore demo dashboard
          </button>
        </div>

        <div className="connect-note">
          Environment: <strong>{status?.environment ?? "sandbox"}</strong> · tokens are stored
          locally in <code>tokens.json</code>.
        </div>
      </div>
    </div>
  );
}

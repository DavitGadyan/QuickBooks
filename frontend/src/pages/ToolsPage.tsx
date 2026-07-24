import type { ToolCatalog } from "../types";
import { api } from "../api";
import { useAsync } from "../useAsync";

export function ToolsPage() {
  const { data, error } = useAsync<ToolCatalog>(api.tools);

  if (error) return <div className="center-muted">Couldn’t load tools: {error}</div>;
  if (!data) return <div className="center-muted">Loading tools…</div>;

  return (
    <>
      <div className="card mcp-hero section-gap-0">
        <div>
          <h2>{data.total} QuickBooks tools over MCP</h2>
          <div className="card-sub" style={{ marginBottom: 0 }}>
            Claude &amp; other MCP clients can call each of these against your company. Register the
            server in <code>claude_desktop_config.json</code> and ask in plain English.
          </div>
        </div>
        <span className="mcp-count-badge">{data.total}</span>
      </div>

      {data.groups.map((g) => (
        <div className="card section-gap" key={g.group}>
          <h2>{g.group}</h2>
          <div className="card-sub">{g.tools.length} tools</div>
          <div className="grid tool-grid">
            {g.tools.map((t) => (
              <div className="tool-card" key={t.name}>
                <code className="tool-name">{t.name}</code>
                <div className="tool-desc">{t.description}</div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </>
  );
}

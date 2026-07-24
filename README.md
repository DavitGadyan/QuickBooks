# QuickBooks Dashboard + MCP Server

A multipage QuickBooks Online dashboard **and** a 43-tool MCP server, sharing one OAuth connection.

![QuickBooks MCP Dashboard demo](docs/screenshots/demo.gif)

An AI-ready QuickBooks Online integration in three parts that share **one** OAuth
connection:

1. **MCP server** (`backend/mcp_server.py`) — exposes **43 QuickBooks tools** (invoices,
   customers, payments, bills, reports, …) over the Model Context Protocol, so Claude or any
   MCP client can read and write your books.
2. **Backend service** (`backend/app/`) — a FastAPI app that owns the QuickBooks OAuth2 flow and
   serves a REST API to the dashboard.
3. **React dashboard** (`frontend/`) — a clean multipage web UI (Overview, Invoices, Customers,
   Expenses, Reports, MCP Tools) with KPIs, a Profit & Loss trend, expense breakdown, A/R aging,
   and a live catalog of the MCP tools.

```
 React dashboard (Vite :5173) ─▶ FastAPI backend (:8000) ─┐
 Claude / MCP client (stdio) ──▶ MCP server ──────────────┤─▶ QuickBooks Online API v3
                                     shared QuickBooksClient + tokens.json
```

Connect once in the dashboard and the MCP server is authorized too — they read the same
`tokens.json`.

---

## Screenshots

> Shown with built-in sample data (no QuickBooks connection required — just click
> **Explore demo dashboard**).

### Overview
![Overview dashboard](docs/screenshots/01-overview.png)

### Invoices
![Invoices](docs/screenshots/02-invoices.png)

### Customers
![Customers](docs/screenshots/03-customers.png)

### Expenses
![Expenses](docs/screenshots/04-expenses.png)

### Reports
![Reports](docs/screenshots/05-reports.png)

### MCP Tools (43 QuickBooks tools over MCP)
![MCP Tools](docs/screenshots/06-mcp-tools.png)

---

## Prerequisites

- **Python 3.10+** and **Node 18+**
- A **QuickBooks Online** account (the free one is fine)
- An **Intuit Developer** app for OAuth keys

### 1. Create an Intuit Developer app (one time)

1. Go to <https://developer.intuit.com> → **Dashboard** → **Create an app** →
   *QuickBooks Online and Payments*.
2. Open **Keys & credentials** and copy the **Client ID** and **Client Secret**
   (use the **Development** keys for sandbox).
3. Under **Redirect URIs**, add exactly:
   ```
   http://localhost:8000/api/auth/callback
   ```
4. Sandbox comes with a pre-loaded test company. To use your real books later, switch to the
   **Production** keys and set `QBO_ENVIRONMENT=production`.

---

## Setup & run

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env                 # then fill in QBO_CLIENT_ID / QBO_CLIENT_SECRET
./run.sh                             # or: uvicorn app.main:app --reload --port 8000
```

Backend is now at <http://localhost:8000> (`GET /api/status` to check).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:5173>.

- Click **Explore demo dashboard** to see the UI immediately with sample data — no keys needed.
- Click **Connect QuickBooks** to authorize; you'll be sent to Intuit and back, and the
  dashboard fills with your real (sandbox) numbers.

---

## The MCP server

The MCP server reuses the same connection. Test it with the MCP Inspector:

```bash
cd backend
source .venv/bin/activate
mcp dev mcp_server.py     # opens the Inspector; try get_company_info, list_customers, report_profit_and_loss
```

Register it with **Claude Desktop** — add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "quickbooks": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/to/QuickBooks/backend/mcp_server.py"],
      "env": {
        "QBO_CLIENT_ID": "your_client_id",
        "QBO_CLIENT_SECRET": "your_client_secret",
        "QBO_ENVIRONMENT": "sandbox"
      }
    }
  }
}
```

Then ask Claude things like *"List my QuickBooks customers"* or *"Run a Profit & Loss for this
year."* (Connect once via the dashboard first so a `tokens.json` exists.)

### Tools (43)

| Group | Tools |
|-------|-------|
| Company & Utilities | `get_company_info`, `run_query` |
| Customers | `list_customers`, `get_customer`, `create_customer`, `update_customer`, `deactivate_customer` |
| Invoices | `list_invoices`, `get_invoice`, `create_invoice`, `update_invoice`, `delete_invoice`, `send_invoice`, `void_invoice` |
| Payments | `list_payments`, `get_payment`, `create_payment`, `delete_payment` |
| Items | `list_items`, `get_item`, `create_item`, `update_item` |
| Vendors | `list_vendors`, `get_vendor`, `create_vendor`, `update_vendor` |
| Bills & Expenses | `list_bills`, `create_bill`, `pay_bill`, `list_expenses`, `create_expense` |
| Estimates | `list_estimates`, `create_estimate` |
| Accounts | `list_accounts`, `get_account`, `create_account` |
| Reports | `report_profit_and_loss`, `report_balance_sheet`, `report_cash_flow`, `report_trial_balance`, `report_ar_aging`, `report_ap_aging`, `report_general` |

---

## Configuration

All backend settings are environment variables (prefix `QBO_`); see `backend/.env.example`.
Key ones:

| Var | Default | Notes |
|-----|---------|-------|
| `QBO_CLIENT_ID` / `QBO_CLIENT_SECRET` | — | From your Intuit app |
| `QBO_ENVIRONMENT` | `sandbox` | `sandbox` or `production` |
| `QBO_REDIRECT_URI` | `http://localhost:8000/api/auth/callback` | Must match the Intuit app |
| `QBO_MINOR_VERSION` | `75` | QBO API minor version |
| `QBO_DEMO_FALLBACK` | `true` | Show sample data when not connected |

---

## Project layout

```
backend/
  app/
    config.py       # settings (QBO_ env vars) + derived URLs
    tokens.py       # rotating token store -> tokens.json
    qbo_client.py   # async QuickBooks client: OAuth, refresh, REST/query/reports
    parsing.py      # P&L / aging report parsers
    demo.py         # sample dashboard data
    service.py      # dashboard aggregation
    catalog.py      # MCP tool catalog (for /api/tools)
    main.py         # FastAPI app: OAuth routes + /api/*
  mcp_server.py     # FastMCP server, 43 tools
frontend/
  src/
    App.tsx, api.ts, types.ts, styles.css
    components/     # TopBar, KpiCard, ProfitLossChart, ExpenseBreakdown,
                    # InvoicesTable, ArAgingCard, McpToolsPanel, ConnectScreen
```

## Notes

- `tokens.json` and `.env` hold secrets and are git-ignored — keep them local.
- QuickBooks refresh tokens rotate and expire after 100 days of inactivity; the client always
  persists the newest one. If it lapses, just reconnect.
- This is a single-user local tool. For multi-user/production, move token storage to an
  encrypted store and run behind HTTPS.

import type {
  Customer,
  Dashboard,
  ExpensesPayload,
  Invoice,
  ReportsSummary,
  Status,
  ToolCatalog,
} from "./types";

async function getJSON<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  status: () => getJSON<Status>("/api/status"),
  dashboard: () => getJSON<Dashboard>("/api/dashboard"),
  tools: () => getJSON<ToolCatalog>("/api/tools"),
  invoices: () => getJSON<Invoice[]>("/api/invoices"),
  customers: () => getJSON<Customer[]>("/api/customers"),
  expenses: () => getJSON<ExpensesPayload>("/api/expenses"),
  reportsSummary: () => getJSON<ReportsSummary>("/api/reports-summary"),
  disconnect: async (): Promise<void> => {
    await fetch("/api/auth/disconnect", { method: "POST" });
  },
  // Full-page redirect into the OAuth flow (backend 302s to Intuit).
  login: () => {
    window.location.href = "/api/auth/login";
  },
};

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value || 0);
}

export function formatCurrencyExact(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value || 0);
}

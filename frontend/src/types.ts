export interface Status {
  connected: boolean;
  environment: string;
  has_credentials: boolean;
  demo_fallback: boolean;
  realm_id: string | null;
  company_name: string | null;
}

export interface Kpis {
  income: number;
  expenses: number;
  net_income: number;
  open_invoices_count: number;
  open_invoices_total: number;
}

export interface TrendPoint {
  month: string;
  income: number;
  expenses: number;
  net: number;
}

export interface BreakdownItem {
  name: string;
  amount: number;
}

export interface Invoice {
  id: string;
  number: string;
  customer: string | null;
  date: string | null;
  due_date: string | null;
  total: number;
  balance: number;
  status: "Paid" | "Open" | "Overdue" | string;
}

export interface AgingBucket {
  bucket: string;
  amount: number;
}

export interface Dashboard {
  connected: boolean;
  demo: boolean;
  environment: string;
  company: { name: string; realm_id?: string | null };
  kpis: Kpis;
  pl_trend: TrendPoint[];
  income_breakdown: BreakdownItem[];
  expense_breakdown: BreakdownItem[];
  recent_invoices: Invoice[];
  ar_aging: AgingBucket[];
}

export interface ToolCatalog {
  total: number;
  groups: { group: string; tools: { name: string; description: string }[] }[];
}

export interface Customer {
  id: string;
  name: string;
  email: string | null;
  phone: string | null;
  balance: number;
  total_billed: number | null;
  since: string | null;
}

export interface ExpenseTxn {
  id: string;
  date: string;
  vendor: string | null;
  category: string | null;
  account: string | null;
  amount: number;
  payment_type: string | null;
}

export interface ExpensesPayload {
  transactions: ExpenseTxn[];
  by_category: BreakdownItem[];
  total: number;
}

export interface BalanceSheet {
  assets: number;
  liabilities: number;
  equity: number;
  asset_breakdown: BreakdownItem[];
  liability_breakdown: BreakdownItem[];
}

export interface ReportsSummary {
  connected: boolean;
  demo: boolean;
  pl_trend: TrendPoint[];
  income_breakdown: BreakdownItem[];
  expense_breakdown: BreakdownItem[];
  profit_and_loss: { income: number; expenses: number; net_income: number };
  balance_sheet: BalanceSheet;
}

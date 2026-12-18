export const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const OFFICER_STORAGE_KEY = "sanchay.officer";

export function getCurrentOfficer(): string | null {
  try {
    return localStorage.getItem(OFFICER_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setCurrentOfficer(officer: string): void {
  try {
    localStorage.setItem(OFFICER_STORAGE_KEY, officer);
  } catch {
    // ignore — per-viewer convenience only
  }
}

export interface Depot {
  id: number;
  code: string;
  name: string;
  zone: string;
  type: string;
  lat: number;
  lng: number;
}

export interface Item {
  id: number;
  pl_number: string;
  description: string;
  category: string;
  criticality: string;
  unit: string;
}

export interface ItemDepotStock {
  depot: Depot;
  on_hand: number | null;
  days_left: number | null;
  status: "critical" | "warning" | "healthy" | "unknown";
}

export interface Summary {
  cover_health_pct: number;
  healthy_count: number;
  warning_count: number;
  critical_count: number;
  total_count: number;
}

export interface ExceptionRow {
  id: number;
  item: Item;
  depot: Depot;
  days_left: number;
  reason: string;
  priority: "critical" | "warning" | "info";
  status: string;
  officer: string;
  assignee: string | null;
  created_at: string;
}

export const EXCEPTION_ALLOWED_TRANSITIONS: Record<string, string[]> = {
  open: ["in_progress", "resolved"],
  in_progress: ["resolved"],
  resolved: [],
};

export interface ProposalScenarioOption {
  option: string;
  qty: number;
  cost: number;
  days_of_cover_gained?: number | null;
  risk_days?: number;
}

export interface Proposal {
  id: number;
  type: "transfer" | "demand";
  item: Item;
  depot: Depot;
  qty: number;
  land_by: string;
  source_depot: Depot | null;
  reasons: string;
  sources: string;
  scenarios: { options?: ProposalScenarioOption[] };
  status: string;
  officer_decision: string | null;
  rule_ids: string[];
  npq_breakdown: NpqBreakdown | Record<string, never>;
}

export interface NpqBreakdown {
  lead_time_days: number;
  coverage_days: number;
  daily_rate: number;
  requirement: number;
  safety_stock: number;
  on_hand: number;
  dues: number;
  pre_cap_npq: number;
  cap_value: number | null;
  final_npq: number;
}

export interface ForecastOut {
  p50: number;
  p10: number;
  p90: number;
  model: string;
  confidence: string;
}

export interface MonthlyForecast {
  month: string;
  p50: number;
  p10: number;
  p90: number;
}

export interface CandidateScore {
  mase: number | null;
  wape: number;
}

export interface ForecastHorizon {
  item: Item;
  depot: Depot;
  model: string;
  confidence: string;
  candidate_scores: Record<string, CandidateScore>;
  months: MonthlyForecast[];
}

export interface PolicyOut {
  service_level: number;
  safety_stock: number;
  reorder_point: number;
  max_qty: number;
  proposed_aac: number;
  reason: string;
  rule_ids: string[];
}

export interface SourceRow {
  kind: "issues" | "stock" | "po" | "lead_time";
  date?: string | null;
  qty?: number | null;
  source_ref?: string | null;
  flag?: string | null;
  on_hand?: number | null;
  po_no?: string | null;
  vendor?: string | null;
  due_date?: string | null;
  status?: string | null;
  ordered?: string | null;
  received?: string | null;
  lead_time_days?: number | null;
}

export interface ItemCard {
  item: Item;
  depot: Depot;
  on_hand: number | null;
  forecast: ForecastOut | null;
  policy: PolicyOut | null;
  days_left: number | null;
  proposals: Proposal[];
  aac_on_record: number | null;
  sources: string[];
}

export interface RunSummary {
  run_id: string;
  trigger: string;
  started_at: string;
  ended_at: string | null;
  duration_seconds: number | null;
  status: "success" | "failed" | "running";
  agents: { agent: string; status: string }[];
}

export interface NodeRun {
  id: number;
  agent: string;
  node: string;
  status: string;
  started_at: string;
  ended_at: string | null;
  rows_in: number;
  rows_out: number;
  notes: string;
}

export interface BodhamAnswer {
  answer: string;
  record_refs: Record<string, unknown>[];
}

export interface ForecastListRow {
  item: Item;
  depot: Depot;
  model: string;
  p50: number;
  p10: number;
  p90: number;
  backtest_error: number;
  confidence: string;
}

export interface OutcomeRow {
  item: Item;
  depot: Depot;
  forecast_p50: number;
  actual_recent_mean: number;
  wape: number;
  bias_pct: number;
}

export interface Outcomes {
  overall_accuracy_pct: number;
  rows: OutcomeRow[];
}

export interface DataStatus {
  data_mode: "synthetic" | "benchmark" | "cris";
  last_import_at: string | null;
  rows_ok: Record<string, number>;
  rows_rejected: Record<string, number>;
}

export interface Benchmark {
  series_scored: number;
  mean_mase: Record<string, number>;
  win_counts: Record<string, number>;
}

export interface Settings {
  service_level_by_criticality: Record<string, number>;
  review_period_months: number;
  default_lot_size: number;
  demand_proposal_write_enabled: boolean;
  scheduler_enabled: boolean;
  last_weekly_run_at: string | null;
  last_daily_run_at: string | null;
}

export interface Rule {
  id: string;
  value: unknown;
  unit: string;
  description: string;
  status: "official" | "assumed" | "to_verify";
  source_title: string;
  source_url: string;
  source_section: string;
}

export interface PolicyListRow {
  item: Item;
  depot: Depot;
  service_level: number;
  safety_stock: number;
  reorder_point: number;
  max_qty: number;
  proposed_aac: number;
  aac_on_record: number | null;
  rule_ids: string[];
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const officer = getCurrentOfficer();
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(officer ? { "X-Officer": officer } : {}),
      ...init?.headers,
    },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`${init?.method ?? "GET"} ${path} failed: ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  summary: () => request<Summary>("/summary"),
  depots: () => request<Depot[]>("/depots"),
  items: (params: { search?: string; criticality?: string } = {}) => {
    const qs = new URLSearchParams(params as Record<string, string>).toString();
    return request<Item[]>(`/items${qs ? `?${qs}` : ""}`);
  },
  itemCard: (pl: string, depotCode: string) => request<ItemCard>(`/items/${pl}/depots/${depotCode}`),
  depotsForItem: (pl: string) => request<ItemDepotStock[]>(`/items/${pl}/depots`),
  exceptions: (params: { status?: string; priority?: string; search?: string; today?: boolean } = {}) => {
    const qs = new URLSearchParams(params as Record<string, string>).toString();
    return request<ExceptionRow[]>(`/exceptions${qs ? `?${qs}` : ""}`);
  },
  forecasts: (params: { confidence?: string } = {}) => {
    const qs = new URLSearchParams(params as Record<string, string>).toString();
    return request<ForecastListRow[]>(`/forecasts${qs ? `?${qs}` : ""}`);
  },
  policies: () => request<PolicyListRow[]>("/policies"),
  proposals: () => request<Proposal[]>("/proposals"),
  decideProposal: (
    id: number,
    decision: "approve" | "change" | "reject",
    opts: { note?: string; qty?: number; land_by?: string } = {},
  ) => request<Proposal>(`/proposals/${id}/decision`, { method: "POST", body: JSON.stringify({ decision, ...opts }) }),
  officers: () => request<string[]>("/officers"),
  settings: () => request<Settings>("/settings"),
  outcomes: () => request<Outcomes>("/outcomes"),
  proposalsCsvUrl: () => `${BASE_URL}/proposals.csv`,
  exceptionsCsvUrl: () => `${BASE_URL}/exceptions.csv`,
  updateException: (id: number, status: string, assignee?: string | null) =>
    request<ExceptionRow>(`/exceptions/${id}`, { method: "PATCH", body: JSON.stringify({ status, assignee }) }),
  sources: (item: string, kind: "issues" | "stock" | "po" | "lead_time", depot?: string) => {
    const qs = new URLSearchParams({ item, kind, ...(depot ? { depot } : {}) }).toString();
    return request<SourceRow[]>(`/sources?${qs}`);
  },
  draftDemandCsvUrl: (proposalId: number) => `${BASE_URL}/proposals/${proposalId}/draft-demand`,
  runs: (limit = 10) => request<RunSummary[]>(`/runs?limit=${limit}`),
  runDetail: (runId: string) => request<NodeRun[]>(`/runs/${runId}`),
  triggerWeekly: () => request<{ run_id: string }>("/runs/weekly", { method: "POST" }),
  triggerDaily: () => request<{ run_id: string }>("/runs/daily", { method: "POST" }),
  bodhamAsk: (question: string) => request<BodhamAnswer>("/bodham/ask", { method: "POST", body: JSON.stringify({ question }) }),
  rules: () => request<Rule[]>("/rules"),
  dataStatus: () => request<DataStatus>("/data-status"),
  forecastHorizon: (pl: string, depotCode: string) => request<ForecastHorizon>(`/items/${pl}/depots/${depotCode}/forecast`),
  benchmark: () => request<Benchmark>("/benchmark"),
};

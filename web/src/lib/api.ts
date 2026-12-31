import { sanchayProduct } from "@/config/products/sanchay";
import { getIdentity } from "@/lib/identity";

export type DecideFirstItem = {
  proposal_id: number;
  pl_number: string;
  description: string;
  depot_code: string;
  days_left: number;
  criticality: string;
  tags: string[];
};

export type DepotCount = { depot_code: string; count: number; items_held: number };

export type WhatChangedThisWeek = {
  aac_moved_count: number;
  lead_time_grew_vendor_count: number;
  donor_depot_count: number;
  low_confidence_count: number;
};

export type HomeOut = {
  week_of: string | null;
  sanchay_accuracy_pct_12w: number;
  aac_accuracy_pct_12w: number;
  items_checked: number;
  depots_checked: number;
  items_at_risk: number;
  decisions_needed: number;
  under_30_days_count: number;
  run_finished_at: string | null;
  median_days_of_cover: number;
  median_days_of_cover_safety: number;
  proposals_waiting: number;
  proposals_waiting_demands: number;
  proposals_waiting_transfers: number;
  decide_first: DecideFirstItem[];
  decide_first_more_count: number;
  what_changed_this_week: WhatChangedThisWeek;
  exceptions_by_depot: DepotCount[];
};

export type ItemRow = {
  pl_number: string;
  description: string;
  depot_code: string;
  pattern: string;
  criticality: string;
  forecast_next_month: number;
  sparkline: number[];
  aac_on_record: number | null;
  proposed_aac: number;
  aac_change_pct: number | null;
  safety_stock: number;
  days_of_cover: number | null;
  confidence_band: string;
};

export type ItemsOut = {
  total: number;
  page: number;
  page_size: number;
  rows: ItemRow[];
};

export type ExceptionRow = {
  proposal_id: number | null;
  pl_number: string;
  description: string;
  depot_code: string;
  days_left: number;
  on_hand: number;
  reorder_point: number;
  forecast_next_month: number;
  open_order_date: string | null;
  open_order_status: "none" | "on_time" | "late";
  open_order_late_days: number | null;
  why: string;
  tags: string[];
};

export type ExceptionsOut = {
  total: number;
  page: number;
  page_size: number;
  summary: {
    under_30_days: number;
    safety: number;
    transfer_possible: number;
    waiting_on_order: number;
    low_confidence: number;
  };
  rows: ExceptionRow[];
  items_checked: number;
  checked_at: string | null;
  closest_to_reorder: { pl_number: string; description: string; depot_code: string; days_of_cover: number; days_until_reorder: number }[];
};

class ApiError extends Error {
  constructor(public status: number, public endpoint: string, public serverMessage: string) {
    super(`${endpoint} failed: ${status} - ${serverMessage}`);
  }
}

/** FastAPI error bodies are either `{"detail": "..."}` or, for a 422,
 * `{"detail": [{"msg": "...", ...}, ...]}` - pull a one-line, readable
 * message out of either shape (or fall back to the raw body) so a
 * thrown ApiError's .message is something an error.tsx can show a
 * user directly, not a JSON blob. */
function extractServerMessage(body: string): string {
  try {
    const parsed = JSON.parse(body) as { detail?: unknown };
    if (typeof parsed.detail === "string") return parsed.detail;
    if (Array.isArray(parsed.detail)) {
      return parsed.detail.map((d) => (d && typeof d === "object" && "msg" in d ? String(d.msg) : JSON.stringify(d))).join("; ");
    }
  } catch {
    // not JSON - fall through to the raw body below
  }
  return body;
}

async function apiGet<T>(path: string, params: Record<string, string | number | undefined> = {}): Promise<T> {
  const identity = await getIdentity();
  const url = new URL(path, sanchayProduct.apiBase);
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) url.searchParams.set(key, String(value));
  }
  const headers: Record<string, string> = { "X-Role": identity.role };
  if (identity.depot) headers["X-Depot"] = identity.depot;
  const res = await fetch(url.toString(), {
    cache: "no-store",
    headers,
  });
  if (!res.ok) {
    const serverMessage = extractServerMessage(await res.text());
    console.error(`[api] GET ${url.toString()} -> ${res.status}: ${serverMessage}`);
    throw new ApiError(res.status, path, serverMessage);
  }
  return res.json() as Promise<T>;
}

export function getHome(opts: { state?: string } = {}) {
  return apiGet<HomeOut>("/sanchay/home", { state: opts.state });
}

export function getItems(opts: {
  q?: string;
  depot?: string;
  pattern?: string;
  criticality?: string;
  page?: number;
  page_size?: number;
  sort?: string;
  state?: string;
} = {}) {
  return apiGet<ItemsOut>("/sanchay/items", {
    workspace: sanchayProduct.workspace,
    q: opts.q,
    depot: opts.depot,
    pattern: opts.pattern,
    criticality: opts.criticality,
    page: opts.page,
    page_size: opts.page_size,
    sort: opts.sort,
    state: opts.state,
  });
}

export function getExceptions(opts: { tab?: string; depot?: string; page?: number; page_size?: number } = {}) {
  return apiGet<ExceptionsOut>("/sanchay/exceptions", {
    workspace: sanchayProduct.workspace,
    tab: opts.tab,
    depot: opts.depot,
    page: opts.page,
    page_size: opts.page_size,
  });
}

export type SeriesPoint = { month: string; actual?: number | null; forecast?: number | null; q10?: number | null; q90?: number | null };

export type SimilarItemOut = {
  pl_number: string;
  description: string;
  similarity_pct: number;
  same_wagon_use: boolean;
  same_family: boolean;
  same_vendor_group: boolean;
  reason: string;
  history: SeriesPoint[];
};

export type ItemDetailOut = {
  pl_number: string;
  description: string;
  depot_code: string;
  criticality: string;
  pattern: string;
  confidence_band: string;
  confidence_reasons: string[];
  tags: string[];
  aac_on_record_monthly: number | null;
  history: SeriesPoint[];
  forecast: SeriesPoint[];
  next_month_forecast: number;
  next_month_range_low: number;
  next_month_range_high: number;
  model: string;
  backtest_accuracy_pct: number;
  on_hand: number;
  reorder_point: number;
  safety_stock: number;
  days_of_cover: number | null;
  aac_on_record: number | null;
  proposed_aac: number;
  aac_change_pct: number | null;
  aac_reasons: string[];
  open_order_qty: number | null;
  open_order_date: string | null;
  open_order_status: "none" | "on_time" | "late";
  open_order_late_days: number | null;
  drivers: Record<string, number>;
  similar_item: SimilarItemOut | null;
};

export function getItemDetail(pl: string, depot: string, opts: { state?: string } = {}) {
  return apiGet<ItemDetailOut>(`/sanchay/items/${encodeURIComponent(pl)}/${encodeURIComponent(depot)}`, { state: opts.state });
}

export type ProposalOptionOut = {
  label: string;
  days_without_stock_low: number;
  days_without_stock_high: number;
  cost_now: number;
  wagons_held_up: number;
  risk: string;
  recommended: boolean;
};

export type ProposalReasonOut = { source: string; text: string; record_ref: string };
export type ProposalCommentOut = { author: string; text: string; created_at: string };
export type ProposalRightsOut = { can_decide: boolean; can_comment: boolean; reason: string };

export type ProposalDetailOut = {
  id: number;
  pl_number: string;
  description: string;
  depot_code: string;
  status: string;
  created_at: string;
  decided_by: string | null;
  decided_at: string | null;
  decision_reason: string | null;
  transfer_qty: number;
  transfer_from_depot: string | null;
  demand_qty: number;
  options: ProposalOptionOut[];
  reasons: ProposalReasonOut[];
  comments: ProposalCommentOut[];
  rights: ProposalRightsOut;
};

export function getProposal(id: number, opts: { state?: string } = {}) {
  return apiGet<ProposalDetailOut>(`/sanchay/proposals/${id}`, { state: opts.state });
}

export type ProposalListRow = {
  id: number;
  pl_number: string;
  description: string;
  depot_code: string;
  status: string;
  transfer_qty: number;
  transfer_from_depot: string | null;
  demand_qty: number;
  created_at: string;
  decided_by: string | null;
  decided_at: string | null;
};

export type ProposalsOut = { total: number; page: number; page_size: number; rows: ProposalListRow[] };

export function getProposals(opts: { status?: string; depot?: string; page?: number; page_size?: number } = {}) {
  return apiGet<ProposalsOut>("/sanchay/proposals", {
    workspace: sanchayProduct.workspace,
    status: opts.status,
    depot: opts.depot,
    page: opts.page,
    page_size: opts.page_size,
  });
}

export type DepotCard = {
  depot_code: string;
  name: string;
  items_held: number;
  median_days_of_cover: number;
  below_reorder_count: number;
  surplus_count: number;
};

export type TransferOpportunity = {
  proposal_id: number;
  pl_number: string;
  description: string;
  from_depot: string;
  to_depot: string;
  quantity: number;
  days_of_cover_gained: number;
};

export type DepotsOut = { cards: DepotCard[]; transfer_opportunities: TransferOpportunity[] };

export function getDepots() {
  return apiGet<DepotsOut>("/sanchay/depots", { workspace: sanchayProduct.workspace });
}

export type AccuracyWeekPoint = { month: string; sanchay_accuracy_pct: number; aac_accuracy_pct: number };
export type AccuracyMiss = {
  pl_number: string;
  description: string;
  depot_code: string;
  month: string;
  actual: number;
  forecast: number;
  abs_error_pct: number;
};
export type PatternAccuracy = { pattern: string; pairs_scored: number; accuracy_pct: number; aac_accuracy_pct: number };

export type AccuracyOut = {
  weeks: number;
  sanchay_accuracy_pct: number;
  aac_accuracy_pct: number;
  pairs_scored: number;
  bias_pct: number;
  low_confidence_count: number;
  series: AccuracyWeekPoint[];
  largest_misses: AccuracyMiss[];
  by_pattern: PatternAccuracy[];
};

export function getAccuracy(weeks = 12) {
  return apiGet<AccuracyOut>("/sanchay/accuracy", { weeks });
}

export type PolicyOut = { policy: Record<string, unknown>; change_history: Record<string, unknown>[] };

export function getPolicy() {
  return apiGet<PolicyOut>("/sanchay/policy");
}

export type SourceCard = {
  key: string;
  name: string;
  description: string;
  method: string;
  connected: boolean;
  last_extract: string | null;
  rows_read: number | null;
};
export type LinkedTool = { name: string; description: string; linked: boolean };
export type ExtractHistoryRow = { ts: string; source: string; rows: number; duration_sec: number; result: string; note: string };
export type SourcesOut = { sources: SourceCard[]; linked_tools: LinkedTool[]; extract_history: ExtractHistoryRow[] };

export function getSources() {
  return apiGet<SourcesOut>("/sanchay/sources");
}

export type SnapshotOut = { as_of: string | null; sources: { name: string; last_extract: string | null; rows: number | null; stale: boolean }[] };

export function getSnapshot(opts: { state?: string } = {}) {
  return apiGet<SnapshotOut>("/sanchay/snapshot", { state: opts.state });
}

export type CoreRun = { id: string; kind: string; status: string; started_at: string; ended_at: string | null; params: Record<string, unknown> };

export function listRuns(limit = 20) {
  return apiGet<CoreRun[]>("/runs", { limit });
}

export type NodeRun = { id: number; run_id: string; step: string; status: string; started_at: string; ended_at: string | null; counts: Record<string, unknown>; notes: string };

export function getRunDetail(runId: string) {
  return apiGet<{ run: CoreRun | null; steps: NodeRun[] }>(`/runs/${runId}`);
}

export type AuditEntry = {
  id: number;
  ts: string;
  actor: string;
  action: string;
  entity_type: string;
  entity_id: string;
  payload_json: string;
  prev_hash: string;
  hash: string;
};

export function getAudit(opts: { entity_type?: string; entity_id?: string } = {}) {
  return apiGet<AuditEntry[]>("/audit", opts);
}

/** The four shared filters every analytics page accepts, read straight
 * off the URL's search params by each analytics page.tsx. */
export type AnalyticsFilters = {
  depot?: string;
  family?: string;
  criticality?: string;
  months?: string;
  q?: string;
  sort?: string;
  dir?: string;
  page_size?: string;
  single_source_sort?: string;
  single_source_dir?: string;
  level_shift_sort?: string;
  level_shift_dir?: string;
  pattern_sort?: string;
  pattern_dir?: string;
};

export type InventoryOut = {
  stock_value: number;
  stock_turns: number;
  surplus_value: number;
  non_moving_value: number;
  stock_value_by_month: { month: string; value: number }[];
  stock_value_by_depot: { depot_code: string; criticality: string; value: number }[];
  bands: { healthy: number; at_risk: number; surplus: number; non_moving: number };
  top_surplus: {
    total: number;
    page: number;
    page_size: number;
    rows: { pl_number: string; description: string; depot_code: string; surplus_qty: number; value: number; needy_depot: string | null }[];
  };
  non_moving: {
    total: number;
    page: number;
    page_size: number;
    rows: { pl_number: string; description: string; depot_code: string; months_since_last_issue: number | null; value: number; action: string }[];
  };
};

/** The backend applies one page/page_size to every table section in a
 * single response (no per-table pagination) - top_surplus and
 * non_moving advance together under one `page` param. */
export function getInventoryAnalytics(
  filters: AnalyticsFilters & { page?: number; non_moving_sort?: string; non_moving_dir?: string } = {},
) {
  return apiGet<InventoryOut>("/sanchay/analytics/inventory", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, q: filters.q, months: filters.months,
    page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
    non_moving_sort: filters.non_moving_sort, non_moving_dir: filters.non_moving_dir,
  });
}

export type AbcVedOut = {
  matrix: { abc: string; ved: string; count: number; value: number }[];
  stat_cards: {
    a_items: { count: number; value: number };
    v_items: { count: number; value: number };
    av_items: { count: number; value: number };
    cd_items: { count: number; value: number };
  };
  control_guide: Record<string, string>;
  table: {
    total: number;
    page: number;
    page_size: number;
    rows: {
      pl_number: string; description: string; family: string; abc_class: string; ved_class: string;
      annual_value: number; service_level: number | null; review_period: string | null; stock_value: number;
    }[];
  };
};

export function getAbcVedAnalytics(filters: AnalyticsFilters & { cell?: string; page?: number } = {}) {
  return apiGet<AbcVedOut>("/sanchay/analytics/abc-ved", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, q: filters.q, months: filters.months,
    cell: filters.cell, page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
  });
}

export type ConsumptionOut = {
  issues_value_12mo: number;
  growth_pct: number;
  pattern_counts: { Seasonal: number; Lumpy: number; Steady: number; New: number };
  by_family_month: { family: string; month: string; qty: number }[];
  seasonality: { family: string; calendar_month: number; index: number }[];
  issues_per_100_wagons: { depot_code: string; value: number }[];
  families_summary: { family: string; issues_12mo: number; share_pct: number; change_pct: number; peak_month: string | null; sparkline: number[] }[];
  movers: {
    total: number;
    page: number;
    page_size: number;
    rows: { pl_number: string; description: string; depot_code: string; last_6mo: number; prior_6mo: number; change_pct: number }[];
  };
  level_shifts: {
    total: number;
    page: number;
    page_size: number;
    rows: { pl_number: string; description: string; depot_code: string; shift_pct: number; note: string }[];
  };
};

export function getConsumptionAnalytics(filters: AnalyticsFilters & { page?: number } = {}) {
  return apiGet<ConsumptionOut>("/sanchay/analytics/consumption", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, months: filters.months,
    q: filters.q, page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
    level_shift_sort: filters.level_shift_sort, level_shift_dir: filters.level_shift_dir,
  });
}

export type VendorsOut = {
  delivered_within_window_pct: number;
  avg_delay_days: number;
  avg_real_lead_time_days: number;
  unreliable_share: number;
  scorecard: {
    total: number;
    page: number;
    page_size: number;
    rows: {
      vendor_name: string; vendor_group: string; orders_count: number; value: number;
      delivered_within_window_pct: number; avg_delay_days: number; real_lt_vs_promised: number; band: string; trend_pct: number;
    }[];
  };
  promised_vs_actual: { promised_days: number; actual_days: number }[];
  on_time_by_quarter: { quarter: string; delivered_within_window_pct: number }[];
  single_source: {
    total: number;
    page: number;
    page_size: number;
    rows: { pl_number: string; description: string; vendor_group: string; vendor_name: string }[];
  };
};

export function getVendorsAnalytics(filters: AnalyticsFilters & { page?: number; single_source_sort?: string; single_source_dir?: string } = {}) {
  return apiGet<VendorsOut>("/sanchay/analytics/vendors", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, q: filters.q, months: filters.months,
    page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
    single_source_sort: filters.single_source_sort, single_source_dir: filters.single_source_dir,
  });
}

export type OrdersOut = {
  open_orders: { count: number; value: number };
  overdue: { count: number; value: number };
  lands_after_stockout_count: number;
  ageing: { bucket: string; count: number; value: number }[];
  value_due_by_month: { month: string; value: number }[];
  at_risk: {
    total: number;
    page: number;
    page_size: number;
    rows: {
      po_no: string; pl_number: string; description: string; depot_code: string; vendor_name: string;
      due_on: string; days_late: number; days_of_cover: number | null; gap_days: number | null; proposal_id: number | null;
    }[];
  };
  funnel: { drafted: number; approved: number; demand_raised: number };
};

export function getOrdersAnalytics(filters: AnalyticsFilters & { page?: number } = {}) {
  return apiGet<OrdersOut>("/sanchay/analytics/orders", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, q: filters.q, months: filters.months,
    page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
  });
}

export type ImpactOut = {
  decided_count: number;
  approval_rate: number;
  median_decide_hours: number | null;
  moved_out_of_30d_count: number;
  by_week: { week: string; approved: number; changed: number; rejected: number }[];
  reject_reasons: { reason: string; count: number }[];
  accuracy_by_pattern: { pattern: string; sanchay_accuracy_pct: number; aac_accuracy_pct: number }[];
  aac_change_value: { buy_more: number; buy_less: number };
  by_depot: {
    total: number;
    page: number;
    page_size: number;
    rows: { depot_code: string; proposals: number; approval_pct: number; median_decide_hours: number | null; value_approved: number }[];
  };
};

export function getImpactAnalytics(filters: AnalyticsFilters & { page?: number } = {}) {
  return apiGet<ImpactOut>("/sanchay/analytics/impact", {
    depot: filters.depot, family: filters.family, criticality: filters.criticality, q: filters.q, months: filters.months,
    page: filters.page, page_size: filters.page_size ?? 10, sort: filters.sort, dir: filters.dir,
    pattern_sort: filters.pattern_sort, pattern_dir: filters.pattern_dir,
  });
}

export { ApiError };

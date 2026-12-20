import { sanchayProduct } from "@/config/products/sanchay";

export type DecideFirstItem = {
  proposal_id: number;
  pl_number: string;
  description: string;
  depot_code: string;
  days_left: number;
  criticality: string;
  tags: string[];
};

export type DepotCount = { depot_code: string; count: number };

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
  days_of_cover: number;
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
};

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function apiGet<T>(path: string, params: Record<string, string | number | undefined> = {}): Promise<T> {
  const url = new URL(path, sanchayProduct.apiBase);
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) url.searchParams.set(key, String(value));
  }
  const res = await fetch(url.toString(), { cache: "no-store" });
  if (!res.ok) {
    const body = await res.text();
    throw new ApiError(res.status, body);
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

export { ApiError };

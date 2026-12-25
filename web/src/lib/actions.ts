"use server";

import { cookies } from "next/headers";
import { revalidatePath } from "next/cache";
import { sanchayProduct } from "@/config/products/sanchay";
import { getIdentity } from "@/lib/identity";
import { VIEWER_COOKIE, isViewerRole, type ViewerRole } from "@/lib/viewerRoles";

async function identityHeaders(opts: { role?: string } = {}): Promise<Record<string, string>> {
  const identity = await getIdentity();
  const headers: Record<string, string> = { "Content-Type": "application/json", "X-Role": opts.role ?? identity.role };
  if (!opts.role && identity.depot) headers["X-Depot"] = identity.depot;
  return headers;
}

async function apiPost<T>(path: string, body: unknown, opts: { role?: string } = {}): Promise<T> {
  const url = new URL(path, sanchayProduct.apiBase);
  const res = await fetch(url.toString(), {
    method: "POST",
    headers: await identityHeaders(opts),
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<T>;
}

async function apiPut<T>(path: string, body: unknown): Promise<T> {
  const url = new URL(path, sanchayProduct.apiBase);
  const res = await fetch(url.toString(), {
    method: "PUT",
    headers: await identityHeaders(),
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json() as Promise<T>;
}

/** Sets the "Viewing as" switcher's cookie (Sidebar.tsx) - the only
 * write path for simulated identity besides the default in
 * config/products/sanchay.ts. See lib/identity.ts. */
export async function setViewerRole(role: ViewerRole) {
  if (!isViewerRole(role)) return;
  const store = await cookies();
  store.set(VIEWER_COOKIE, role, { path: "/", maxAge: 60 * 60 * 24 * 365, sameSite: "lax" });
}

export async function decideProposal(
  proposalId: number,
  decision: "approve" | "change" | "reject",
  opts: { transferQty?: number; demandQty?: number; note?: string; rejectReason?: string; checked?: boolean } = {},
) {
  await apiPost(`/sanchay/proposals/${proposalId}/decide`, {
    decision,
    transfer_qty: opts.transferQty,
    demand_qty: opts.demandQty,
    note: opts.note ?? "",
    reject_reason: opts.rejectReason,
    checked: opts.checked ?? false,
    actor: (await getIdentity()).actor,
  });
  revalidatePath(`/proposals/${proposalId}`);
  revalidatePath("/proposals");
  revalidatePath("/");
  revalidatePath("/exceptions");
}

export async function saveProposalDraft(proposalId: number, transferQty: number, demandQty: number) {
  await apiPost(`/sanchay/proposals/${proposalId}/draft`, {
    transfer_qty: transferQty,
    demand_qty: demandQty,
    actor: (await getIdentity()).actor,
  });
}

export async function undoProposal(proposalId: number) {
  await apiPost(`/sanchay/proposals/${proposalId}/undo`, { actor: (await getIdentity()).actor });
  revalidatePath(`/proposals/${proposalId}`);
  revalidatePath("/proposals");
  revalidatePath("/");
}

export async function commentOnProposal(proposalId: number, text: string) {
  await apiPost(`/sanchay/proposals/${proposalId}/comments`, { author: (await getIdentity()).actor, text });
  revalidatePath(`/proposals/${proposalId}`);
}

export async function markForecastReviewed(pl: string, depot: string) {
  await apiPost(`/sanchay/items/${encodeURIComponent(pl)}/${encodeURIComponent(depot)}/reviewed`, {
    actor: (await getIdentity()).actor,
  });
  revalidatePath(`/items/${encodeURIComponent(pl)}/${depot}`);
}

export async function startRun(kind: "weekly" | "nightly" = "weekly") {
  const result = await apiPost<{ run_id: string; status: string }>(
    `/sanchay/runs?kind=${kind}&sync=true`,
    { workspace: sanchayProduct.workspace, params: {} },
    { role: "admin" },
  );
  revalidatePath("/run");
  revalidatePath("/");
  return result;
}

export async function retryRun(runId: string, kind: "weekly" | "nightly" = "weekly") {
  const result = await apiPost<{ run_id: string; status: string }>(
    `/sanchay/runs?kind=${kind}&sync=true`,
    { workspace: sanchayProduct.workspace, params: {}, run_id: runId },
    { role: "admin" },
  );
  revalidatePath("/run");
  revalidatePath("/");
  return result;
}

export type PolicyPreview = {
  items_changed: number;
  safety_stock_total_before: number;
  safety_stock_total_after: number;
  safety_stock_pct_change: number;
  items_newly_below_reorder_point: number;
  stock_value_delta_rs: number;
};

export async function savePolicyDraft(serviceLevelByCriticality: Record<string, number>) {
  await apiPut("/sanchay/policy/draft", {
    service_level_by_criticality: serviceLevelByCriticality,
    actor: (await getIdentity()).actor,
  });
  revalidatePath("/policy");
}

export async function previewPolicyDraft() {
  return apiPost<PolicyPreview>("/sanchay/policy/draft/preview", {});
}

export async function sendPolicyDraft() {
  await apiPost("/sanchay/policy/draft/send", { actor: (await getIdentity()).actor });
  revalidatePath("/policy");
}

export async function testSourceConnection(name: string) {
  return apiPost<{ source: string; ok: boolean; rows: number | null; detail: string }>(
    `/sanchay/sources/${name}/test`,
    {},
    { role: "admin" },
  );
}

export type AskResult = {
  answer: string;
  used_llm: boolean;
  figures: Record<string, unknown>;
  sources: { source: string; text: string }[];
  follow_ups: string[];
  proposal_id: number | null;
};

export async function askBodham(question: string, pl: string, depot: string) {
  return apiPost<AskResult>("/sanchay/ask", { question, pl_number: pl, depot_code: depot });
}

export async function extractSourcesNow() {
  await apiPost("/sanchay/sources/extract", { actor: sanchayProduct.identity.actor }, { role: "admin" });
  revalidatePath("/sources");
}

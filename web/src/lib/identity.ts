import { cookies } from "next/headers";
import { VIEWERS, VIEWER_COOKIE, isViewerRole, type ViewerRole } from "./viewerRoles";

/** Server-only (imports next/headers) - the "Viewing as" switcher's
 * cookie is the one other place simulated identity now comes from,
 * alongside config/products/sanchay.ts's default. Never import this
 * from a "use client" file - see viewerRoles.ts for the client-safe
 * labels/metadata. */
export async function getViewerRole(): Promise<ViewerRole> {
  const store = await cookies();
  const value = store.get(VIEWER_COOKIE)?.value;
  return value && isViewerRole(value) ? value : "stores_officer";
}

export async function getIdentity() {
  return VIEWERS[await getViewerRole()];
}

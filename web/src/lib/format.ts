/**
 * Every generated depot code is "WD-<letter>" / "Wagon depot <letter>"
 * (see data/sanchay/depots.csv) - a fixed naming convention, not a
 * number, so expanding it here isn't the "no hardcoded figures" rule.
 * Screens that already get a joined `name` from the API (Depots,
 * Data sources) don't need this.
 */
export function depotName(code: string | null | undefined): string {
  if (!code) return "-";
  return code.startsWith("WD-") ? `Wagon depot ${code.slice(3)}` : code;
}

/** `as_of` is a date-only string (no time component) - shows "Today" when it
 * matches the current date, else a plain "D MMM YYYY", never a raw ISO string. */
export function formatExtractDate(iso: string | null | undefined): string {
  if (!iso) return "Never";
  const today = new Date().toISOString().slice(0, 10);
  if (iso === today) return "Today";
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
}

/** Short "D MMM" form used for order/delivery dates in tables (ref/02, ref/04,
 * proposals), never a raw ISO string. */
export function formatShortDate(iso: string | null | undefined): string {
  if (!iso) return "-";
  return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

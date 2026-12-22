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

/** Indian money format: plain grouped rupees under 1 lakh (ref/03 "Rs 986"),
 * lakh/crore words at and above that (ref/05 "Rs 18.4 lakh", ref/09
 * "Rs 21 lakh") - never a raw number. */
export function formatMoneyIndian(n: number): string {
  const sign = n < 0 ? "-" : "";
  const abs = Math.abs(n);
  if (abs >= 1e7) return `${sign}Rs ${(abs / 1e7).toFixed(1).replace(/\.0$/, "")} crore`;
  if (abs >= 1e5) return `${sign}Rs ${(abs / 1e5).toFixed(1).replace(/\.0$/, "")} lakh`;
  return `${sign}Rs ${abs.toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;
}

/** AAC is a unit count (pieces a year), not money (ref/03, ref/04 "7,200", "17,400") - grouped, no currency symbol. */
export function formatQtyIndian(n: number): string {
  return n.toLocaleString("en-IN", { maximumFractionDigits: 0 });
}

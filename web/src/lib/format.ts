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

/** Shared categorical palette for every chart primitive - only the design
 * tokens already defined in globals.css, cycled (at full then reduced
 * opacity) rather than ever introducing a new colour. */
export const SERIES_COLORS = [
  "var(--color-action)",
  "var(--color-pass)",
  "var(--color-violet)",
  "var(--color-amber)",
  "var(--color-fail)",
];

export function seriesColor(index: number): string {
  const base = SERIES_COLORS[index % SERIES_COLORS.length];
  const cycle = Math.floor(index / SERIES_COLORS.length);
  return cycle === 0 ? base : `color-mix(in srgb, ${base} ${Math.max(40, 100 - cycle * 25)}%, white)`;
}

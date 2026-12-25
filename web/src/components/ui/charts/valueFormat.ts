import { formatMoneyIndian, formatQtyIndian } from "@/lib/format";

/** A function prop can't cross the server-to-client component boundary
 * (it isn't serializable), so every chart takes this plain string
 * instead of a formatter callback and resolves it internally. */
export type ValueFormat = "money" | "qty" | "plain" | "percent";

export function resolveValueFormat(format: ValueFormat = "plain"): (v: number) => string {
  if (format === "money") return formatMoneyIndian;
  if (format === "qty") return formatQtyIndian;
  if (format === "percent") return (v) => `${(v * 100).toFixed(0)}%`;
  return (v) => v.toLocaleString("en-IN", { maximumFractionDigits: 1 });
}

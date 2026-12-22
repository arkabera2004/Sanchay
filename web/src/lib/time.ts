export function isWithinWindowOf(isoTimestamp: string, windowMs: number): boolean {
  return Date.now() - new Date(isoTimestamp).getTime() < windowMs;
}

/** "today at 09:14" if isoTimestamp falls on the current calendar day, else "on 7 Dec at 09:14". */
export function formatDecisionTime(isoTimestamp: string): string {
  const d = new Date(isoTimestamp);
  const now = new Date();
  const sameDay = d.toDateString() === now.toDateString();
  const time = d.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false });
  if (sameDay) return `today at ${time}`;
  const date = d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
  return `on ${date} at ${time}`;
}

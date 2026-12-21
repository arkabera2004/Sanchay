export function isWithinWindowOf(isoTimestamp: string, windowMs: number): boolean {
  return Date.now() - new Date(isoTimestamp).getTime() < windowMs;
}

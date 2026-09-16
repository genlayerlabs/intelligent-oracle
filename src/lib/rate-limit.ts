export interface RateLimitConfig {
  windowMs: number;
  maxRequests: number;
}

interface Bucket {
  windowStart: number;
  count: number;
}

// Best-effort, per-server-instance fixed-window counter. It resets on cold
// start and is not shared across instances, so it is a spend cap against a
// single sustained caller, not an exact global quota.
const buckets = new Map<string, Bucket>();

export function checkRateLimit(
  key: string,
  { windowMs, maxRequests }: RateLimitConfig,
  now = Date.now(),
): boolean {
  const bucket = buckets.get(key);
  if (!bucket || now - bucket.windowStart >= windowMs) {
    buckets.set(key, { windowStart: now, count: 1 });
    return true;
  }

  if (bucket.count >= maxRequests) return false;

  bucket.count += 1;
  return true;
}

export function _resetRateLimitsForTests(): void {
  buckets.clear();
}

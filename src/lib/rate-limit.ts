export interface RateLimitConfig {
  windowMs: number;
  maxRequests: number;
}

interface Bucket {
  windowStart: number;
  count: number;
}

// Hard cap on tracked keys. Keys come from caller-controlled headers, so an
// attacker rotating them must not be able to grow this map without bound.
export const MAX_BUCKETS = 10_000;

// Best-effort, per-server-instance fixed-window counter. It resets on cold
// start and is not shared across instances, so it is a spend cap against a
// single sustained caller, not an exact global quota.
//
// Insertion order tracks windowStart (a key is deleted and re-inserted when
// its window rolls over), so the oldest entries are always at the front.
const buckets = new Map<string, Bucket>();

function evictStale(now: number, windowMs: number): void {
  for (const [key, bucket] of buckets) {
    if (now - bucket.windowStart < windowMs) break;
    buckets.delete(key);
  }

  while (buckets.size >= MAX_BUCKETS) {
    const oldest = buckets.keys().next();
    if (oldest.done) break;
    buckets.delete(oldest.value);
  }
}

export function checkRateLimit(
  key: string,
  { windowMs, maxRequests }: RateLimitConfig,
  now = Date.now(),
): boolean {
  const bucket = buckets.get(key);
  if (bucket && now - bucket.windowStart < windowMs) {
    if (bucket.count >= maxRequests) return false;
    bucket.count += 1;
    return true;
  }

  buckets.delete(key);
  evictStale(now, windowMs);
  buckets.set(key, { windowStart: now, count: 1 });
  return true;
}

export function _resetRateLimitsForTests(): void {
  buckets.clear();
}

export function _bucketCountForTests(): number {
  return buckets.size;
}

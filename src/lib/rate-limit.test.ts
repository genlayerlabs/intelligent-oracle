import { beforeEach, describe, expect, it } from "vitest";
import {
  MAX_BUCKETS,
  _bucketCountForTests,
  _resetRateLimitsForTests,
  checkRateLimit,
} from "./rate-limit";

describe("checkRateLimit", () => {
  beforeEach(() => {
    _resetRateLimitsForTests();
  });

  it("allows requests under the limit within the window", () => {
    const config = { windowMs: 1000, maxRequests: 3 };
    expect(checkRateLimit("client-a", config, 0)).toBe(true);
    expect(checkRateLimit("client-a", config, 100)).toBe(true);
    expect(checkRateLimit("client-a", config, 200)).toBe(true);
  });

  it("rejects requests once the limit is reached within the window", () => {
    const config = { windowMs: 1000, maxRequests: 2 };
    expect(checkRateLimit("client-b", config, 0)).toBe(true);
    expect(checkRateLimit("client-b", config, 10)).toBe(true);
    expect(checkRateLimit("client-b", config, 20)).toBe(false);
  });

  it("resets the count once the window elapses", () => {
    const config = { windowMs: 1000, maxRequests: 1 };
    expect(checkRateLimit("client-c", config, 0)).toBe(true);
    expect(checkRateLimit("client-c", config, 500)).toBe(false);
    expect(checkRateLimit("client-c", config, 1000)).toBe(true);
  });

  it("tracks separate keys independently", () => {
    const config = { windowMs: 1000, maxRequests: 1 };
    expect(checkRateLimit("client-d", config, 0)).toBe(true);
    expect(checkRateLimit("client-e", config, 0)).toBe(true);
  });

  it("evicts expired buckets instead of retaining them forever", () => {
    const config = { windowMs: 1000, maxRequests: 5 };
    for (let i = 0; i < 50; i++) checkRateLimit(`stale-${i}`, config, 0);
    expect(_bucketCountForTests()).toBe(50);

    checkRateLimit("fresh", config, 5000);
    expect(_bucketCountForTests()).toBe(1);
  });

  it("caps the number of tracked keys when callers rotate them", () => {
    const config = { windowMs: 60_000, maxRequests: 5 };
    for (let i = 0; i < MAX_BUCKETS + 500; i++) {
      checkRateLimit(`rotating-${i}`, config, i);
    }
    expect(_bucketCountForTests()).toBeLessThanOrEqual(MAX_BUCKETS);
  });

  it("still enforces the limit for an active key after eviction pressure", () => {
    const config = { windowMs: 60_000, maxRequests: 2 };
    expect(checkRateLimit("active", config, 0)).toBe(true);
    expect(checkRateLimit("active", config, 1)).toBe(true);
    expect(checkRateLimit("active", config, 2)).toBe(false);
  });
});

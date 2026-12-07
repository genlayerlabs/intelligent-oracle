import { describe, expect, it, vi } from "vitest";
import { isRateLimitError, isTransientRpcError, mapSettledWithLimit, withRetry } from "@/lib/rpc-throttle";

const noSleep = () => Promise.resolve();

describe("rpc throttle", () => {
  it("recognises rate limits and transient failures", () => {
    expect(isRateLimitError(new Error("HTTP request failed. Status: 429"))).toBe(true);
    expect(isRateLimitError(new Error("Rate limit exceeded"))).toBe(true);
    expect(isRateLimitError(new Error("wrapped", { cause: new Error("Too Many Requests") }))).toBe(true);
    expect(isRateLimitError(new Error("execution failed"))).toBe(false);
    expect(isTransientRpcError(new TypeError("Failed to fetch"))).toBe(true);
    expect(isTransientRpcError(new Error("Contract 0x1 not found"))).toBe(false);
  });

  it("retries rate-limited calls with backoff, then gives up", async () => {
    let calls = 0;
    const fn = vi.fn(async () => {
      calls += 1;
      if (calls < 3) throw new Error("429 Too Many Requests");
      return "ok";
    });
    expect(await withRetry(fn, { sleep: noSleep })).toBe("ok");
    expect(fn).toHaveBeenCalledTimes(3);

    const always = vi.fn(async () => { throw new Error("rate limit"); });
    await expect(withRetry(always, { retries: 2, sleep: noSleep })).rejects.toThrow("rate limit");
    expect(always).toHaveBeenCalledTimes(3);

    const fatal = vi.fn(async () => { throw new Error("execution failed"); });
    await expect(withRetry(fatal, { sleep: noSleep })).rejects.toThrow("execution failed");
    expect(fatal).toHaveBeenCalledTimes(1);
  });

  it("bounds concurrency and keeps order", async () => {
    let inFlight = 0;
    let peak = 0;
    const results = await mapSettledWithLimit([1, 2, 3, 4, 5, 6, 7, 8, 9], 4, async (n) => {
      inFlight += 1;
      peak = Math.max(peak, inFlight);
      await new Promise((resolve) => setTimeout(resolve, 5));
      inFlight -= 1;
      if (n === 5) throw new Error("boom");
      return n * 2;
    });
    expect(peak).toBe(4);
    expect(results.map((r) => (r.status === "fulfilled" ? r.value : "x"))).toEqual([2, 4, 6, 8, "x", 12, 14, 16, 18]);
    expect(await mapSettledWithLimit([], 4, async () => 1)).toEqual([]);
  });
});

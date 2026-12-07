// Read pacing for node RPCs. Hosted Studio allows about 30 requests a minute per client, so
// the explorer must not fire one get_dict per market at once, and must back off on 429.

function messageOf(error: unknown): string {
  if (error instanceof Error) {
    const cause = (error as { cause?: unknown }).cause;
    return cause ? `${error.message} ${messageOf(cause)}` : error.message;
  }
  return String(error ?? "");
}

/** The RPC refused the call for load (HTTP 429, "rate limit", "server busy"). */
export function isRateLimitError(error: unknown): boolean {
  return /\b429\b|rate.?limit|too many requests|server busy|execution slots occupied|retry later/i.test(messageOf(error));
}

/** The call never got an answer about the contract: load, transport or gateway failures. */
export function isTransientRpcError(error: unknown): boolean {
  return isRateLimitError(error) || /failed to fetch|fetch failed|network ?error|timed? ?out|timeout|unreachable|\b50[234]\b|ECONNRESET/i.test(messageOf(error));
}

export interface RetryOptions {
  retries?: number;
  baseMs?: number;
  maxMs?: number;
  isRetryable?: (error: unknown) => boolean;
  sleep?: (ms: number) => Promise<void>;
}

const defaultSleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

/** Retry `fn` with exponential backoff (and jitter) while the error is retryable. */
export async function withRetry<T>(fn: () => Promise<T>, options: RetryOptions = {}): Promise<T> {
  const { retries = 4, baseMs = 1500, maxMs = 20_000, isRetryable = isRateLimitError, sleep = defaultSleep } = options;
  for (let attempt = 0; ; attempt += 1) {
    try {
      return await fn();
    } catch (error) {
      if (attempt >= retries || !isRetryable(error)) throw error;
      const delay = Math.min(maxMs, baseMs * 2 ** attempt);
      await sleep(delay / 2 + Math.random() * (delay / 2));
    }
  }
}

/** `Promise.allSettled` over `items` with at most `limit` calls in flight. Order is kept. */
export async function mapSettledWithLimit<T, R>(
  items: readonly T[],
  limit: number,
  fn: (item: T, index: number) => Promise<R>,
): Promise<PromiseSettledResult<R>[]> {
  const results: PromiseSettledResult<R>[] = new Array(items.length);
  let next = 0;
  const worker = async () => {
    while (next < items.length) {
      const index = next;
      next += 1;
      try {
        results[index] = { status: "fulfilled", value: await fn(items[index], index) };
      } catch (reason) {
        results[index] = { status: "rejected", reason };
      }
    }
  };
  await Promise.all(Array.from({ length: Math.max(1, Math.min(limit, items.length)) }, worker));
  return results;
}

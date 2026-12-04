// Limits mirror the v2 contracts (intelligent-contracts/src/common/validation.py and the kinds).

export const KINDS = ["web", "tweet_proxy"] as const;
export const RESOLUTION_MODES = ["not_before_date", "event_before_deadline"] as const;
export const RESOLVE_POLICIES = ["owner", "allowlist", "anyone", "anyone_after_grace"] as const;

export const MIN_OUTCOMES = 2;
export const MAX_OUTCOMES = 64;
export const MAX_RULES = 50;
export const MAX_RESOLVERS = 50;
export const MAX_TEXT = 4000;
export const MAX_MARKET_ID = 200;
export const MAX_SOURCE_URLS = 10;
export const MAX_DOMAINS = 50;
export const MAX_SECONDS = 10 * 365 * 24 * 3600;
export const MAX_SENTINEL = 200;
export const RESERVED_OUTCOMES = ["UNDETERMINED", "ERROR"] as const;

/** Soft limits: readable labels and a manageable source list. */
export const SOFT_MAX_OUTCOME_CHARS = 40;
export const RECOMMENDED_MIN_DOMAINS = 3;
export const RECOMMENDED_MAX_DOMAINS = 5;

/**
 * Sources that never work as web evidence: X/Twitter pages do not render for validators (use
 * the tweet_proxy kind instead) and t.co is a redirector.
 */
export const DEFAULT_DENY_LIST: readonly string[] = ["x.com", "twitter.com", "t.co"];

/** Catch-all outcome labels that make a multi-outcome market exhaustive. */
export const CATCH_ALL_OUTCOME_RE = /\b(?:other|others|none|neither|no winner|nobody|no one|anyone else|any other)\b/i;

export const HANDLE_RE = /^[A-Za-z0-9_]{1,15}$/;

// Types for the deterministic market-spec linter. No runtime dependencies: this folder can be
// copied into any TypeScript project (agents, runners, CI) as-is.

export type LintSeverity = "error" | "warning" | "info";

export interface LintIssue {
  /** Stable machine code, e.g. `outcomes.duplicate`. */
  code: string;
  severity: LintSeverity;
  /** Field path in the market spec, e.g. `potentialOutcomes` or `resolutionURLs.2`. */
  path: string;
  message: string;
}

export interface LintResult {
  /** True when there is no error. Warnings and info never block. */
  ok: boolean;
  issues: LintIssue[];
  errors: LintIssue[];
  warnings: LintIssue[];
  infos: LintIssue[];
}

export type CatalogStatus = "direct" | "alt" | "blocked";

export interface CatalogEntry {
  status: CatalogStatus;
  alternative?: string;
}

/** Looks a host up in a source catalogue. Return undefined for an unknown host. */
export type CatalogLookup = (host: string) => CatalogEntry | undefined;

export interface LintOptions {
  /** "Now" for date rules. Defaults to the current time. */
  now?: Date | string;
  /**
   * Root domains that may never be a source (subdomains included). Defaults to
   * DEFAULT_DENY_LIST. Pass [] to disable.
   */
  denyList?: readonly string[];
  /** Optional source catalogue (direct / alternative / blocked hosts). */
  catalog?: CatalogLookup;
}

/**
 * The market spec the linter reads: the same camelCase JSON the app's wizard and assistant
 * produce (see docs/market-spec.schema.json). Every field is optional here because the linter
 * reports what is missing instead of throwing.
 */
export interface MarketSpecInput {
  kind?: unknown;
  predictionMarketId?: unknown;
  title?: unknown;
  description?: unknown;
  potentialOutcomes?: unknown;
  rules?: unknown;
  dataSourceDomains?: unknown;
  resolutionURLs?: unknown;
  resolutionDate?: unknown;
  /** v1 name of resolutionDate; read when resolutionDate is absent. */
  earliestResolutionDate?: unknown;
  resolutionMode?: unknown;
  noEventOutcome?: unknown;
  targetHandle?: unknown;
  evidenceProxyUrl?: unknown;
  noEventSentinel?: unknown;
  anchorRequired?: unknown;
  resolvePolicy?: unknown;
  resolvers?: unknown;
  graceSeconds?: unknown;
  allowAdminVoid?: unknown;
  voidDelaySeconds?: unknown;
  refundAfterSeconds?: unknown;
}

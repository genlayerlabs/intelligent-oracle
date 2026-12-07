import {
  refundWindow,
  statusInfo,
  timeRule,
  voidState,
  whenMs,
  type Oracle,
  type OracleAttempt,
  type StatusKind,
} from "@/lib/oracle-state";

// Resolution summary for the oracle page, built from the on-chain attempt log (v2 keeps every
// completed attempt in the contract). Works on every network: no Studio-only transaction API.

export interface ResolutionSource {
  kind: "domain" | "url" | "post";
  value: string;
}

export interface AttemptView {
  index: number;
  attemptKey: string;
  /** resolved | undetermined | error */
  status: string;
  outcome: string;
  evidenceUrl: string;
  /** Pages the verdict rests on (from source_url / relevant_sources). */
  sources: string[];
  reasoning?: string;
  evidence?: string;
  held: boolean;
  recordedAt?: string;
  caller: string;
}

export interface ResolutionSummary {
  status: StatusKind;
  title?: string;
  outcome?: string;
  potentialOutcomes: string[];
  sources: ResolutionSource[];
  consensusReasoning?: string;
  /** Newest first. */
  attempts: AttemptView[];
  lastAttempt?: AttemptView;
  resolvedAt?: string;
  resolutionDate?: string;
  resolutionMode?: string;
  /** not_before_date: resolving opens at this ISO time. */
  opensAt?: string;
  locked: boolean;
  deadlinePassed?: boolean;
  voidKind?: string;
  voidReason?: string;
  pendingVoid?: { executableAt?: string; executable: boolean; reason?: string };
  refund?: { expiresAt?: string; expirable: boolean };
}

function collectSources(oracle: Oracle): ResolutionSource[] {
  const sources: ResolutionSource[] = [];
  for (const value of oracle.data_source_domains ?? []) if (value.trim()) sources.push({ kind: "domain", value });
  for (const value of oracle.resolution_urls ?? []) if (value.trim()) sources.push({ kind: "url", value });
  if (oracle.kind === "tweet_proxy" && oracle.target_handle) sources.push({ kind: "post", value: `@${oracle.target_handle}` });
  return sources;
}

function iso(ms: number | undefined) {
  return ms === undefined ? undefined : new Date(ms).toISOString();
}

export function attemptView(attempt: OracleAttempt): AttemptView {
  const relevant = attempt.analysis?.relevantSources ?? [];
  const sources = relevant.length > 0
    ? relevant
    : attempt.sourceUrl.split(",").map((s) => s.trim()).filter(Boolean);
  return {
    index: attempt.index,
    attemptKey: attempt.attemptKey,
    status: attempt.status || "unknown",
    outcome: attempt.outcome,
    evidenceUrl: attempt.evidenceUrl,
    sources,
    reasoning: attempt.analysis?.reasoning ?? attempt.analysis?.raw,
    evidence: attempt.analysis?.evidence || attempt.evidenceText || undefined,
    held: Boolean(attempt.analysis?.held),
    recordedAt: attempt.recordedAt || undefined,
    caller: attempt.caller,
  };
}

export function buildResolutionSummary(oracle: Oracle, now = Date.now()): ResolutionSummary {
  const status = statusInfo(oracle);
  const attempts = [...(oracle.attempts ?? [])].map(attemptView).sort((a, b) => b.index - a.index);
  const rule = timeRule(oracle, now);
  const pending = voidState(oracle, now);
  const refund = refundWindow(oracle, now);
  const outcome = oracle.outcome?.trim();
  return {
    status: status.kind,
    title: oracle.title,
    outcome: status.kind === "resolved" ? outcome || "Unknown" : undefined,
    potentialOutcomes: oracle.potential_outcomes ?? [],
    sources: collectSources(oracle),
    consensusReasoning: oracle.analysis?.reasoning ?? oracle.analysis?.raw,
    attempts,
    lastAttempt: attempts[0],
    resolvedAt: oracle.resolved_at || undefined,
    resolutionDate: oracle.resolution_date,
    resolutionMode: oracle.resolution_mode,
    opensAt: iso(rule.opensAt),
    locked: rule.locked,
    deadlinePassed: rule.deadlinePassed,
    voidKind: oracle.void_kind || undefined,
    voidReason: oracle.void_reason || undefined,
    pendingVoid: pending.pending ? { executableAt: iso(pending.executableAt), executable: pending.executable, reason: pending.reason } : undefined,
    refund: refund.enabled ? { expiresAt: iso(refund.expiresAt), expirable: refund.expirable } : undefined,
  };
}

/** Sorting key for explorer lists. */
export function resolutionTime(oracle: Oracle): number {
  return whenMs(oracle.resolution_date) ?? 0;
}

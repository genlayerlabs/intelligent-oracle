import type { Address } from "genlayer-js/types";
import { parseIsoWhen } from "@/lib/lint";

// ---------------------------------------------------------------------------
// Oracle v2 state, read from `get_dict()` (intelligent-contracts/CONTRACT_API.md), and the
// pure rules the UI derives from it: status, who may resolve, the time rule, a pending void,
// the refund window, and revert tags.
// ---------------------------------------------------------------------------

export const OUTCOME_CODE_VOID = 2n ** 128n - 1n;

export type OracleStatus = "Active" | "Error" | "Resolved" | "Void";

export interface OracleAnalysis {
  outcome?: string;
  reasoning?: string;
  relevantSources?: string[];
  evidence?: string;
  held?: string;
  /** The analysis string when it was not JSON. */
  raw?: string;
}

export interface OracleAttempt {
  index: number;
  attemptKey: string;
  evidenceUrl: string;
  sourceUrl: string;
  outcome: string;
  /** resolved | undetermined | error */
  status: string;
  analysis: OracleAnalysis | null;
  evidenceText: string;
  recordedAt: string;
  caller: string;
}

export interface AdminLogEntry {
  action: string;
  reason: string;
  at: string;
  by: string;
}

export interface Oracle {
  address: Address;
  contract_version?: string;
  kind?: string;
  prediction_market_id?: string;
  title?: string;
  description?: string;
  potential_outcomes: string[];
  rules: string[];
  data_source_domains: string[];
  resolution_urls: string[];
  resolution_date?: string;
  /** v1 name of resolution_date. */
  earliest_resolution_date?: string;
  resolution_mode?: string;
  no_event_outcome?: string;
  owner?: string;
  creator?: string;
  resolve_policy?: string;
  resolvers: string[];
  grace_seconds: number;
  allow_admin_void: boolean;
  void_delay_seconds: number;
  refund_after_seconds: number;
  status?: string;
  outcome?: string | null;
  /** Decimal string (bigint does not survive JSON caching). */
  outcome_code?: string;
  analysis: OracleAnalysis | null;
  source_url?: string;
  evidence_text?: string;
  resolved_at?: string;
  void_kind?: string;
  void_reason?: string;
  void_announced_at?: string;
  void_executable_at?: string;
  admin_log: AdminLogEntry[];
  attempt_count: number;
  attempts: OracleAttempt[];
  // kind web
  evidence_mode?: string;
  // kind tweet_proxy
  target_handle?: string;
  evidence_proxy_url?: string;
  anchor_required?: boolean;
  anchor_url?: string;
  anchor_post_id?: string;
  no_event_sentinel?: string;
  /** Set by the app while a freshly created oracle has not been deployed yet. */
  deploying?: boolean;
}

function toPlainObject(value: unknown): Record<string, unknown> {
  if (!value) return {};
  if (value instanceof Map) return Object.fromEntries(value);
  if (Array.isArray(value)) {
    try {
      return Object.fromEntries(value as Iterable<readonly [PropertyKey, unknown]>);
    } catch {
      return {};
    }
  }
  return typeof value === "object" ? (value as Record<string, unknown>) : {};
}

function str(value: unknown): string | undefined {
  return typeof value === "string" ? value : undefined;
}

function strList(value: unknown): string[] {
  return Array.isArray(value) ? value.filter((item): item is string => typeof item === "string" && item.length > 0) : [];
}

function num(value: unknown): number {
  if (typeof value === "bigint") return Number(value);
  if (typeof value === "number" && Number.isFinite(value)) return value;
  if (typeof value === "string" && value.trim() && Number.isFinite(Number(value))) return Number(value);
  return 0;
}

function bigintString(value: unknown): string | undefined {
  if (typeof value === "bigint") return value.toString();
  if (typeof value === "number" && Number.isInteger(value)) return String(value);
  if (typeof value === "string" && /^\d+$/.test(value)) return value;
  return undefined;
}

/** `analysis` is a JSON string on v2 (`{"outcome","reasoning",...}`); v1 sent free text. */
export function parseAnalysis(value: unknown): OracleAnalysis | null {
  if (value === null || value === undefined || value === "") return null;
  let object: Record<string, unknown> | null = null;
  if (typeof value === "string") {
    try {
      const parsed = JSON.parse(value) as unknown;
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) object = parsed as Record<string, unknown>;
    } catch {
      return value.trim() ? { raw: value } : null;
    }
    if (!object) return { raw: value };
  } else {
    object = toPlainObject(value);
  }
  const reasoning = str(object.reasoning) ?? str(object.justification);
  const relevant = Array.isArray(object.relevant_sources) ? strList(object.relevant_sources) : undefined;
  return {
    outcome: str(object.outcome),
    reasoning,
    relevantSources: relevant,
    evidence: str(object.evidence),
    held: str(object.held),
    raw: reasoning ? undefined : str(object.raw),
  };
}

export function normalizeAttempt(value: unknown, index: number): OracleAttempt {
  const o = toPlainObject(value);
  return {
    index,
    attemptKey: str(o.attempt_key) ?? "",
    evidenceUrl: str(o.evidence_url) ?? "",
    sourceUrl: str(o.source_url) ?? "",
    outcome: str(o.outcome) ?? "",
    status: str(o.status) ?? "",
    analysis: parseAnalysis(o.analysis),
    evidenceText: str(o.evidence_text) ?? "",
    recordedAt: str(o.recorded_at) ?? "",
    caller: str(o.caller) ?? "",
  };
}

export function normalizeOracle(address: Address, value: unknown): Oracle {
  const o = toPlainObject(value);
  const attempts = Array.isArray(o.attempts) ? o.attempts.map((attempt, index) => normalizeAttempt(attempt, index)) : [];
  const adminLog = Array.isArray(o.admin_log)
    ? o.admin_log.map((entry) => {
        const e = toPlainObject(entry);
        return { action: str(e.action) ?? "", reason: str(e.reason) ?? "", at: str(e.at) ?? "", by: str(e.by) ?? "" };
      })
    : [];
  const resolutionDate = str(o.resolution_date) ?? str(o.earliest_resolution_date);
  return {
    address,
    contract_version: str(o.contract_version),
    kind: str(o.kind) ?? (o.contract_version ? undefined : "web"),
    prediction_market_id: str(o.prediction_market_id),
    title: str(o.title),
    description: str(o.description),
    potential_outcomes: strList(o.potential_outcomes),
    rules: strList(o.rules),
    data_source_domains: strList(o.data_source_domains),
    resolution_urls: strList(o.resolution_urls),
    resolution_date: resolutionDate,
    earliest_resolution_date: resolutionDate,
    resolution_mode: str(o.resolution_mode) ?? "not_before_date",
    no_event_outcome: str(o.no_event_outcome),
    owner: str(o.owner),
    creator: str(o.creator),
    // v1 oracles had no policy and let anyone resolve.
    resolve_policy: str(o.resolve_policy) ?? (o.contract_version ? "owner" : "anyone"),
    resolvers: strList(o.resolvers),
    grace_seconds: num(o.grace_seconds),
    allow_admin_void: o.allow_admin_void === true,
    void_delay_seconds: num(o.void_delay_seconds),
    refund_after_seconds: num(o.refund_after_seconds),
    status: str(o.status),
    outcome: str(o.outcome) ?? null,
    outcome_code: bigintString(o.outcome_code),
    analysis: parseAnalysis(o.analysis),
    source_url: str(o.source_url),
    evidence_text: str(o.evidence_text),
    resolved_at: str(o.resolved_at),
    void_kind: str(o.void_kind),
    void_reason: str(o.void_reason),
    void_announced_at: str(o.void_announced_at),
    void_executable_at: str(o.void_executable_at),
    admin_log: adminLog,
    attempt_count: Math.max(num(o.attempt_count), attempts.length),
    attempts,
    evidence_mode: str(o.evidence_mode),
    target_handle: str(o.target_handle),
    evidence_proxy_url: str(o.evidence_proxy_url),
    anchor_required: typeof o.anchor_required === "boolean" ? o.anchor_required : undefined,
    anchor_url: str(o.anchor_url),
    anchor_post_id: str(o.anchor_post_id),
    no_event_sentinel: str(o.no_event_sentinel),
  };
}

// ---------------------------------------------------------------------------
// Derived state
// ---------------------------------------------------------------------------

export type StatusKind = "deploying" | "active" | "error" | "resolved" | "void";

export interface StatusInfo {
  kind: StatusKind;
  label: string;
  final: boolean;
  /** A new attempt is allowed. */
  retryable: boolean;
}

export function statusInfo(oracle: Pick<Oracle, "status" | "deploying">): StatusInfo {
  if (oracle.deploying) return { kind: "deploying", label: "Deploying", final: false, retryable: false };
  switch (oracle.status) {
    case "Resolved":
      return { kind: "resolved", label: "Resolved", final: true, retryable: false };
    case "Void":
      return { kind: "void", label: "Void", final: true, retryable: false };
    case "Error":
      // v2: Error is not terminal. The last attempt failed; resolving again is allowed.
      return { kind: "error", label: "Error · retryable", final: false, retryable: true };
    default:
      return { kind: "active", label: "Active", final: false, retryable: true };
  }
}

export function whenMs(value: string | undefined): number | undefined {
  if (!value) return undefined;
  const parsed = parseIsoWhen(value);
  if (parsed) return parsed.date.getTime();
  const fallback = new Date(value).getTime();
  return Number.isNaN(fallback) ? undefined : fallback;
}

export interface TimeRule {
  /** Resolving is refused until `opensAt` (not_before_date). */
  locked: boolean;
  opensAt?: number;
  /** event_before_deadline: the deadline has passed. */
  deadlinePassed?: boolean;
}

export function timeRule(oracle: Pick<Oracle, "resolution_date" | "resolution_mode">, now = Date.now()): TimeRule {
  const at = whenMs(oracle.resolution_date);
  if (at === undefined) return { locked: false };
  if (oracle.resolution_mode === "event_before_deadline") {
    return { locked: false, opensAt: undefined, deadlinePassed: now >= at };
  }
  return { locked: now < at, opensAt: at };
}

export interface ResolvePermission {
  allowed: boolean;
  /** Why not, for display. */
  reason?: string;
  /** For anyone_after_grace: when everyone may resolve. */
  openToAllAt?: number;
}

function sameAddress(a?: string, b?: string) {
  return Boolean(a && b && a.toLowerCase() === b.toLowerCase());
}

/** Mirrors the contract's policy check (CONTRACT_API.md, "Resolve policy"). */
export function resolvePermission(
  oracle: Pick<Oracle, "owner" | "resolve_policy" | "resolvers" | "grace_seconds" | "resolution_date" | "status" | "deploying">,
  wallet: string | undefined,
  now = Date.now(),
): ResolvePermission {
  const status = statusInfo(oracle);
  if (status.final) return { allowed: false, reason: "This oracle is final." };
  if (status.kind === "deploying") return { allowed: false, reason: "The oracle is still deploying." };
  const policy = oracle.resolve_policy ?? "owner";
  if (policy === "anyone") return { allowed: true };
  const isOwner = sameAddress(wallet, oracle.owner);
  const isResolver = (oracle.resolvers ?? []).some((address) => sameAddress(address, wallet));
  if (policy === "anyone_after_grace") {
    const base = whenMs(oracle.resolution_date);
    const openToAllAt = base === undefined ? undefined : base + (oracle.grace_seconds ?? 0) * 1000;
    if (isOwner || isResolver) return { allowed: true, openToAllAt };
    if (openToAllAt !== undefined && now >= openToAllAt) return { allowed: true, openToAllAt };
    if (!wallet) return { allowed: false, reason: "Connect a wallet to resolve.", openToAllAt };
    return { allowed: false, reason: "Only the owner and listed resolvers can resolve during the grace period.", openToAllAt };
  }
  if (!wallet) return { allowed: false, reason: "Connect the owner's wallet to resolve." };
  if (isOwner) return { allowed: true };
  if (policy === "allowlist" && isResolver) return { allowed: true };
  return {
    allowed: false,
    reason: policy === "allowlist" ? "Only the owner and listed resolvers can resolve this oracle." : "Only the owner can resolve this oracle.",
  };
}

export interface VoidState {
  /** An owner void is announced and not yet executed. */
  pending: boolean;
  executableAt?: number;
  /** The announced delay has passed: the owner may execute. */
  executable: boolean;
  reason?: string;
}

export function voidState(oracle: Pick<Oracle, "void_announced_at" | "void_executable_at" | "void_reason" | "status">, now = Date.now()): VoidState {
  if (oracle.status === "Void" || oracle.status === "Resolved" || !oracle.void_announced_at) {
    return { pending: false, executable: false };
  }
  const executableAt = whenMs(oracle.void_executable_at);
  return {
    pending: true,
    executableAt,
    executable: executableAt !== undefined && now >= executableAt,
    reason: oracle.void_reason || undefined,
  };
}

export interface RefundWindow {
  enabled: boolean;
  /** When anyone may call expire(). */
  expiresAt?: number;
  expirable: boolean;
}

export function refundWindow(oracle: Pick<Oracle, "refund_after_seconds" | "resolution_date" | "status">, now = Date.now()): RefundWindow {
  const seconds = oracle.refund_after_seconds ?? 0;
  const base = whenMs(oracle.resolution_date);
  if (!seconds || base === undefined) return { enabled: false, expirable: false };
  const expiresAt = base + seconds * 1000;
  const final = oracle.status === "Resolved" || oracle.status === "Void";
  return { enabled: true, expiresAt, expirable: !final && now >= expiresAt };
}

export function outcomeCodeLabel(oracle: Pick<Oracle, "outcome_code" | "potential_outcomes">): string | undefined {
  if (oracle.outcome_code === undefined) return undefined;
  const code = BigInt(oracle.outcome_code);
  if (code === 0n) return "0 (pending)";
  if (code === OUTCOME_CODE_VOID) return "2^128 − 1 (void, refund)";
  const outcome = oracle.potential_outcomes[Number(code) - 1];
  return outcome ? `${code} (${outcome})` : String(code);
}

// ---------------------------------------------------------------------------
// Revert tags (VERDICTS_AND_ERRORS.md)
// ---------------------------------------------------------------------------

export type RevertTag = "EXPECTED" | "EXTERNAL" | "TRANSIENT" | "LLM_ERROR";

export interface ParsedRevert {
  tag?: RevertTag;
  text: string;
  /** Message for the user. */
  message: string;
  retryable: boolean;
}

const TAG_RE = /\[(EXPECTED|EXTERNAL|TRANSIENT|LLM_ERROR)\]\s*([^\n"\\]*)/;

export function parseRevert(error: unknown): ParsedRevert {
  const raw = error instanceof Error ? `${error.message} ${String((error as { cause?: unknown }).cause ?? "")}` : String(error ?? "");
  const match = TAG_RE.exec(raw);
  if (!match) return { text: raw, message: raw, retryable: false };
  const tag = match[1] as RevertTag;
  const text = match[2].trim().replace(/[.\s]+$/, "") + ".";
  switch (tag) {
    case "TRANSIENT":
      return { tag, text, message: `The source was unavailable. Try again later (${text})`, retryable: true };
    case "LLM_ERROR":
      return { tag, text, message: "Validators could not get a usable answer from the model. Try again later.", retryable: true };
    case "EXTERNAL":
      return { tag, text, message: `The source answered but could not be used: ${text} Try different evidence.`, retryable: false };
    default:
      return { tag, text, message: text === "unauthorized." ? "This wallet may not resolve this oracle." : text, retryable: false };
  }
}

/** Attempt key for one click: stable across a retry of the same click. */
export function newAttemptKey(now = Date.now()) {
  return `app:${now.toString(36)}:${Math.floor(Math.random() * 36 ** 6).toString(36)}`;
}

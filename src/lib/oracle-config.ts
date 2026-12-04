import type { CalldataEncodable } from "genlayer-js/types";
import { z, type ZodError } from "zod";
import {
  KINDS,
  lintMarketSpec,
  MAX_OUTCOMES,
  normalizeDomain,
  RESOLUTION_MODES,
  RESOLVE_POLICIES,
  type LintIssue,
  type LintOptions,
} from "@/lib/lint";

// ---------------------------------------------------------------------------
// Market config: the camelCase "market spec" the wizard edits, the assistant proposes and
// "Copy JSON" exports (schema: docs/market-spec.schema.json). `oracleConfigToCreateParams`
// turns it into the v2 factory's `create_oracle(kind, params)` call.
//
// Two tiers (see CLAUDE.md, Wizard Architecture):
//   - parseOracleDraft: permissive, only flags present-but-malformed values.
//   - parseOracleConfig: strict, the deploy gate. Runs every lint *error*.
// Both delegate the contract rules to the deterministic linter in src/lib/lint.
// ---------------------------------------------------------------------------

export const DEFAULT_REFUND_AFTER_SECONDS = 14 * 24 * 3600;
export const DEFAULT_RESOLVE_POLICY = "anyone" as const;

export type OracleKind = (typeof KINDS)[number];
export type ResolutionMode = (typeof RESOLUTION_MODES)[number];
export type ResolvePolicy = (typeof RESOLVE_POLICIES)[number];

export function defaultResolutionMode(kind: string | undefined): ResolutionMode {
  return kind === "tweet_proxy" ? "event_before_deadline" : "not_before_date";
}

const trimmedList = z.array(z.string().trim());
const seconds = z.number().int();

const candidateShape = {
  kind: z.enum(KINDS).optional(),
  predictionMarketId: z.string().trim().optional(),
  title: z.string().trim().optional(),
  description: z.string().trim().optional(),
  potentialOutcomes: trimmedList.max(MAX_OUTCOMES, `Use at most ${MAX_OUTCOMES} outcomes.`).optional(),
  rules: trimmedList.optional(),
  dataSourceDomains: trimmedList.optional(),
  resolutionURLs: trimmedList.optional(),
  resolutionDate: z.string().trim().optional(),
  resolutionMode: z.enum(RESOLUTION_MODES).optional(),
  noEventOutcome: z.string().trim().optional(),
  targetHandle: z.string().trim().optional(),
  evidenceProxyUrl: z.string().trim().optional(),
  noEventSentinel: z.string().trim().optional(),
  anchorRequired: z.boolean().optional(),
  resolvePolicy: z.enum(RESOLVE_POLICIES).optional(),
  resolvers: trimmedList.optional(),
  graceSeconds: seconds.optional(),
  allowAdminVoid: z.boolean().optional(),
  voidDelaySeconds: seconds.optional(),
  refundAfterSeconds: seconds.optional(),
};

/** What the assistant may send: every field optional. Also the wizard's editable draft. */
export const oracleConfigCandidateSchema = z.object(candidateShape);

/** Map v1 field names onto v2 ones so pasted v1 JSON keeps working. */
export function normalizeLegacyConfig(input: unknown): unknown {
  if (!input || typeof input !== "object" || Array.isArray(input)) return input;
  const record = { ...(input as Record<string, unknown>) };
  if (record.resolutionDate === undefined && typeof record.earliestResolutionDate === "string") {
    record.resolutionDate = record.earliestResolutionDate;
  }
  delete record.earliestResolutionDate;
  return record;
}

function addLintIssues(
  config: Record<string, unknown>,
  context: z.RefinementCtx,
  filter: (issue: LintIssue) => boolean,
  options?: LintOptions,
) {
  const result = lintMarketSpec(config, options);
  for (const issue of result.errors) {
    if (!filter(issue)) continue;
    context.addIssue({
      code: "custom",
      message: issue.message,
      path: issue.path ? issue.path.split(".").map((part) => (/^\d+$/.test(part) ? Number(part) : part)) : [],
    });
  }
}

export const oracleConfigSchema = z
  .preprocess(
    normalizeLegacyConfig,
    z.object({
      kind: z.enum(KINDS).default("web"),
      predictionMarketId: z.string().trim().optional(),
      title: z.string({ error: "A title is required." }).trim().min(1, "A title is required."),
      description: z.string({ error: "A description is required." }).trim().min(1, "A description is required."),
      potentialOutcomes: z
        .array(z.string().trim().min(1, "Outcomes can't be empty."), { error: "Provide at least two outcomes." })
        .min(2, "Provide at least two outcomes.")
        .max(MAX_OUTCOMES, `Use at most ${MAX_OUTCOMES} outcomes.`),
      rules: z
        .array(z.string().trim().min(1, "Rule can't be empty."), { error: "At least one rule is required." })
        .min(1, "At least one rule is required."),
      dataSourceDomains: z.array(z.string().trim().min(1, "Domain can't be empty.")).default([]),
      resolutionURLs: z.array(z.string().trim().min(1, "URL can't be empty.")).default([]),
      resolutionDate: z.string({ error: "Resolution date is required." }).trim().min(1, "Resolution date is required."),
      resolutionMode: z.enum(RESOLUTION_MODES).optional(),
      noEventOutcome: z.string().trim().default(""),
      targetHandle: z.string().trim().default(""),
      evidenceProxyUrl: z.string().trim().default(""),
      noEventSentinel: z.string().trim().default(""),
      anchorRequired: z.boolean().default(true),
      resolvePolicy: z.enum(RESOLVE_POLICIES).default(DEFAULT_RESOLVE_POLICY),
      resolvers: z.array(z.string().trim().min(1, "Address can't be empty.")).default([]),
      graceSeconds: seconds.default(0),
      allowAdminVoid: z.boolean().default(false),
      voidDelaySeconds: seconds.default(0),
      refundAfterSeconds: seconds.default(DEFAULT_REFUND_AFTER_SECONDS),
    }),
  )
  .transform((config) => ({ ...config, resolutionMode: config.resolutionMode ?? defaultResolutionMode(config.kind) }))
  .superRefine((config, context) => {
    addLintIssues(config, context, () => true);
  });

// Lint codes that only say "this is missing". The permissive draft check skips them so empty
// fields stay quiet until touched (strict validation reports them).
const REQUIRED_CODES = new Set([
  "title.required",
  "description.required",
  "rules.required",
  "date.required",
  "sources.missing",
  "outcomes.count",
  "outcomes.empty",
  "no_event.required",
  "tweet.handle_invalid",
  "tweet.proxy_invalid",
  "policy.resolvers_required",
  "policy.grace_required",
  "void.delay_required",
]);

export const oracleConfigDraftSchema = z
  .preprocess(normalizeLegacyConfig, z.object(candidateShape))
  .superRefine((config, context) => {
    const present = (value: unknown) => typeof value === "string" ? value.trim().length > 0 : value !== undefined;
    addLintIssues(config, context, (issue) => {
      if (!REQUIRED_CODES.has(issue.code)) return true;
      // A present value that is still invalid is "malformed", not "missing".
      if (issue.code === "tweet.handle_invalid") return present(config.targetHandle);
      if (issue.code === "tweet.proxy_invalid") return present(config.evidenceProxyUrl);
      if (issue.code === "outcomes.count") return (config.potentialOutcomes?.length ?? 0) > MAX_OUTCOMES;
      return false;
    });
  });

export const proposeOracleConfigOutputSchema = z.object({
  status: z.enum(["valid", "invalid"]),
  config: z.any().optional(),
  issues: z.array(z.string()),
  warnings: z.array(z.string()).optional(),
  /** For an invalid draft: the normalized candidate, so the UI can show and fix it. */
  draft: z.any().optional(),
});

export type OracleConfig = z.output<typeof oracleConfigSchema>;

export function parseOracleConfig(input: unknown) {
  return oracleConfigSchema.safeParse(input);
}

export function parseOracleDraft(input: unknown) {
  return oracleConfigDraftSchema.safeParse(input);
}

/** Lint warnings and info for display (errors come from the schemas). */
export function lintOracleDraft(input: unknown, options?: LintOptions) {
  const normalized = normalizeLegacyConfig(input) as Record<string, unknown>;
  return lintMarketSpec({ ...normalized, kind: normalized?.kind ?? "web" }, options);
}

export function evaluateOracleConfig(input: unknown, options?: LintOptions) {
  const parsedCandidate = oracleConfigCandidateSchema.safeParse(normalizeLegacyConfig(input));
  const candidate = parsedCandidate.success ? normalizeAiCandidate(parsedCandidate.data) : input;
  const parsed = parseOracleConfig(candidate);
  const warnings = lintOracleDraft(candidate, options).warnings.map((issue) => `${issue.path ? `${issue.path}: ` : ""}${issue.message}`);
  if (parsed.success) {
    return {
      status: "valid" as const,
      config: parsed.data,
      issues: [] as string[],
      warnings,
    };
  }

  return {
    status: "invalid" as const,
    config: undefined,
    issues: parsed.error.issues.map(formatIssue),
    warnings,
    draft: parsedCandidate.success ? candidate : undefined,
  };
}

function normalizeAiCandidate(candidate: z.infer<typeof oracleConfigCandidateSchema>) {
  const next = { ...candidate };
  if (!next.kind && next.targetHandle) next.kind = "tweet_proxy";
  const hasDomains = (next.dataSourceDomains ?? []).some((value) => value.trim());
  const hasResolutionURLs = (next.resolutionURLs ?? []).some((value) => value.trim());
  if (hasDomains && hasResolutionURLs) next.resolutionURLs = [];
  if (next.kind === "tweet_proxy") {
    next.dataSourceDomains = [];
    next.resolutionURLs = [];
  }
  return next;
}

export function formatValidationError(error: ZodError) {
  return error.issues.map(formatIssue).join(" ");
}

function formatIssue(issue: ZodError["issues"][number]) {
  const path = issue.path.length ? `${issue.path.join(".")}: ` : "";
  return `${path}${issue.message}`;
}

/** A market id for the contract when the user leaves it blank (required, ≤ 200 chars). */
export function generateMarketId(now = Date.now()) {
  return `io-${now.toString(36)}-${Math.floor(Math.random() * 36 ** 4).toString(36)}`;
}

/**
 * `create_oracle(kind, params)` arguments. `params` holds the constructor's named parameters;
 * never `owner` (the factory sets the caller as owner). Seconds are sent as integers.
 */
export function oracleConfigToCreateParams(
  config: OracleConfig,
  marketId = config.predictionMarketId?.trim() || generateMarketId(),
): { kind: OracleKind; params: Map<string, CalldataEncodable> } {
  const params = new Map<string, CalldataEncodable>([
    ["prediction_market_id", marketId],
    ["title", config.title],
    ["description", config.description],
    ["potential_outcomes", config.potentialOutcomes],
    ["rules", config.rules],
    ["resolution_date", config.resolutionDate],
    ["resolution_mode", config.resolutionMode],
    ["resolve_policy", config.resolvePolicy],
    ["refund_after_seconds", BigInt(config.refundAfterSeconds)],
  ]);
  if (config.noEventOutcome) params.set("no_event_outcome", config.noEventOutcome);
  if (config.resolvers.length > 0) params.set("resolvers", config.resolvers);
  if (config.graceSeconds > 0) params.set("grace_seconds", BigInt(config.graceSeconds));
  if (config.allowAdminVoid) {
    params.set("allow_admin_void", true);
    params.set("void_delay_seconds", BigInt(config.voidDelaySeconds));
  }

  if (config.kind === "web") {
    const domains = config.dataSourceDomains.map(normalizeDomain).filter(Boolean);
    if (domains.length > 0) params.set("data_source_domains", domains);
    else params.set("resolution_urls", config.resolutionURLs);
  } else {
    params.set("target_handle", config.targetHandle.replace(/^@/, ""));
    params.set("evidence_proxy_url", config.evidenceProxyUrl);
    params.set("anchor_required", config.anchorRequired);
    if (config.noEventSentinel) params.set("no_event_sentinel", config.noEventSentinel);
  }

  return { kind: config.kind, params };
}

/** The exported market spec: only the fields that matter for the config's kind. */
export function oracleConfigToSpec(config: OracleConfig) {
  const base = {
    kind: config.kind,
    ...(config.predictionMarketId ? { predictionMarketId: config.predictionMarketId } : {}),
    title: config.title,
    description: config.description,
    potentialOutcomes: config.potentialOutcomes,
    rules: config.rules,
    resolutionDate: config.resolutionDate,
    resolutionMode: config.resolutionMode,
    ...(config.noEventOutcome ? { noEventOutcome: config.noEventOutcome } : {}),
  };
  const sources = config.kind === "web"
    ? { dataSourceDomains: config.dataSourceDomains, resolutionURLs: config.resolutionURLs }
    : {
        targetHandle: config.targetHandle,
        evidenceProxyUrl: config.evidenceProxyUrl,
        anchorRequired: config.anchorRequired,
        ...(config.noEventSentinel ? { noEventSentinel: config.noEventSentinel } : {}),
      };
  return {
    ...base,
    ...sources,
    resolvePolicy: config.resolvePolicy,
    ...(config.resolvers.length ? { resolvers: config.resolvers } : {}),
    ...(config.graceSeconds ? { graceSeconds: config.graceSeconds } : {}),
    allowAdminVoid: config.allowAdminVoid,
    ...(config.allowAdminVoid ? { voidDelaySeconds: config.voidDelaySeconds } : {}),
    refundAfterSeconds: config.refundAfterSeconds,
  };
}

export function oracleConfigToJson(config: OracleConfig) {
  return JSON.stringify(oracleConfigToSpec(config), null, 2);
}

/** The claim a SourceCheck preflight judges a page against (≤ 2000 chars). */
export function sourceCheckClaim(config: Pick<OracleConfig, "title" | "description" | "rules" | "potentialOutcomes">) {
  const text = [
    config.title,
    config.description,
    `Outcomes: ${config.potentialOutcomes.join(" / ")}.`,
    ...config.rules,
  ].join(" ").replace(/\s+/g, " ").trim();
  return text.length > 2000 ? `${text.slice(0, 1997)}...` : text;
}

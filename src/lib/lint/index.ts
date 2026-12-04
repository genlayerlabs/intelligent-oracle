// Deterministic market-spec linter (A3/A5).
//
//   import { lintMarketSpec } from "@/lib/lint";
//   const result = lintMarketSpec(spec, { now: new Date() });
//   if (!result.ok) console.log(formatLintReport(result));
//
// Errors are what the v2 factory or the oracle constructor would reject, plus wording that
// would make the market pay a side for a source failure. Warnings and info are drafting
// advice. The linter never fetches anything: a clean result does not prove that a source will
// answer the market (use SourceCheck for that).

import {
  CATCH_ALL_OUTCOME_RE,
  DEFAULT_DENY_LIST,
  HANDLE_RE,
  KINDS,
  MAX_DOMAINS,
  MAX_MARKET_ID,
  MAX_OUTCOMES,
  MAX_RESOLVERS,
  MAX_RULES,
  MAX_SECONDS,
  MAX_SENTINEL,
  MAX_SOURCE_URLS,
  MAX_TEXT,
  MIN_OUTCOMES,
  RECOMMENDED_MAX_DOMAINS,
  RECOMMENDED_MIN_DOMAINS,
  RESERVED_OUTCOMES,
  RESOLUTION_MODES,
  RESOLVE_POLICIES,
  SOFT_MAX_OUTCOME_CHARS,
} from "./constants";
import { latestEventDate, parseIsoWhen, toDate, utcDay } from "./dates";
import { deniedRoot, isPrivateHost, isValidDomain, normalizeDomain, parseHttpUrl, urlDepth } from "./sources";
import { hasFailureRule, MARKUP_TAG, mapsSourceFailureToOutcome, mentionsPrivateEvidence, requestsUnsupportedTweetScope } from "./text";
import type { LintIssue, LintOptions, LintResult, LintSeverity, MarketSpecInput } from "./types";

export * from "./constants";
export * from "./types";
export { normalizeDomain, parseHttpUrl } from "./sources";
export { parseIsoWhen } from "./dates";
export { mapsSourceFailureToOutcome, requestsUnsupportedTweetScope } from "./text";

const ADDRESS_RE = /^0x[0-9a-fA-F]{40}$/;

function str(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

function strList(value: unknown): string[] | null {
  if (value === undefined || value === null) return [];
  if (!Array.isArray(value)) return null;
  return value.map((item) => (typeof item === "string" ? item.trim() : String(item ?? "").trim()));
}

function seconds(value: unknown): number | null {
  if (value === undefined || value === null || value === "") return 0;
  const n = typeof value === "bigint" ? Number(value) : typeof value === "string" ? Number(value) : value;
  return typeof n === "number" && Number.isInteger(n) ? n : null;
}

export function lintMarketSpec(input: unknown, options: LintOptions = {}): LintResult {
  const issues: LintIssue[] = [];
  const add = (severity: LintSeverity, code: string, path: string, message: string) =>
    issues.push({ severity, code, path, message });

  if (!input || typeof input !== "object" || Array.isArray(input)) {
    add("error", "spec.not_object", "", "The market spec must be a JSON object.");
    return summarize(issues);
  }
  const spec = input as MarketSpecInput;
  const now = toDate(options.now);
  const denyList = options.denyList ?? DEFAULT_DENY_LIST;

  // ── kind ──────────────────────────────────────────────────────────────────────
  const kind = str(spec.kind) || "web";
  if (!(KINDS as readonly string[]).includes(kind)) {
    add("error", "kind.invalid", "kind", `kind must be one of: ${KINDS.join(", ")}.`);
  }

  // ── text fields ───────────────────────────────────────────────────────────────
  const marketId = str(spec.predictionMarketId);
  if (marketId.length > MAX_MARKET_ID) add("error", "market_id.too_long", "predictionMarketId", `Market id is limited to ${MAX_MARKET_ID} characters.`);

  const title = str(spec.title);
  const description = str(spec.description);
  if (!title) add("error", "title.required", "title", "A title is required.");
  else if (title.length > MAX_TEXT) add("error", "title.too_long", "title", `Title is limited to ${MAX_TEXT} characters.`);
  if (!description) add("error", "description.required", "description", "A description is required.");
  else if (description.length > MAX_TEXT) add("error", "description.too_long", "description", `Description is limited to ${MAX_TEXT} characters.`);

  // ── outcomes ──────────────────────────────────────────────────────────────────
  const outcomes = strList(spec.potentialOutcomes);
  if (outcomes === null) {
    add("error", "outcomes.type", "potentialOutcomes", "potentialOutcomes must be a list of strings.");
  } else {
    if (outcomes.length < MIN_OUTCOMES || outcomes.length > MAX_OUTCOMES) {
      add("error", "outcomes.count", "potentialOutcomes", `Use ${MIN_OUTCOMES} to ${MAX_OUTCOMES} outcomes (got ${outcomes.length}).`);
    }
    outcomes.forEach((outcome, index) => {
      if (!outcome) add("error", "outcomes.empty", `potentialOutcomes.${index}`, `Outcome ${index + 1} is empty.`);
      else if (outcome.length > SOFT_MAX_OUTCOME_CHARS) add("warning", "outcomes.long", `potentialOutcomes.${index}`, `Keep outcome labels short (${SOFT_MAX_OUTCOME_CHARS} characters or fewer); put detail in the rules.`);
      if ((RESERVED_OUTCOMES as readonly string[]).includes(outcome.toUpperCase())) {
        add("error", "outcomes.reserved", `potentialOutcomes.${index}`, `"${outcome}" is reserved: UNDETERMINED and ERROR cannot be outcomes.`);
      }
    });
    const seen = new Set<string>();
    for (const outcome of outcomes.filter(Boolean)) {
      const key = outcome.toLowerCase();
      if (seen.has(key)) {
        add("error", "outcomes.duplicate", "potentialOutcomes", `Outcomes must be unique (case-insensitive): "${outcome}" repeats.`);
        break;
      }
      seen.add(key);
    }
    if (outcomes.length > 2 && !outcomes.some((o) => CATCH_ALL_OUTCOME_RE.test(o))) {
      add("warning", "outcomes.coverage", "potentialOutcomes", 'With more than two outcomes, add a catch-all such as "Other" or "None" so every real result maps to exactly one outcome.');
    }
  }

  // ── rules ─────────────────────────────────────────────────────────────────────
  const rules = strList(spec.rules);
  if (rules === null) {
    add("error", "rules.type", "rules", "rules must be a list of strings.");
  } else {
    const filled = rules.filter(Boolean);
    if (filled.length === 0) add("error", "rules.required", "rules", "At least one rule is required.");
    if (filled.length > MAX_RULES) add("error", "rules.count", "rules", `Use at most ${MAX_RULES} rules.`);
    rules.forEach((rule, index) => {
      if (rule.length > MAX_TEXT) add("error", "rules.too_long", `rules.${index}`, `Rule ${index + 1} is longer than ${MAX_TEXT} characters.`);
      if (MARKUP_TAG.test(rule)) add("warning", "rules.markup", `rules.${index}`, `Rule ${index + 1} contains markup tags; write plain text.`);
    });
    if (filled.length > 0 && !hasFailureRule([description, ...filled])) {
      add("info", "rules.failure_rule", "rules", "Say what happens on source failure or ambiguity: the market stays undetermined (refund), never a side.");
    }
  }

  // ── silent refund ─────────────────────────────────────────────────────────────
  const prose = [description, ...(rules ?? [])].filter(Boolean).join(". ");
  for (const outcome of outcomes ?? []) {
    if (outcome && mapsSourceFailureToOutcome(prose, outcome)) {
      add("error", "rules.silent_refund", "rules", `The wording maps a source failure to "${outcome}". Source outage, ambiguity or "cannot determine" must leave the market undetermined (refund), never pay a side.`);
      break;
    }
  }
  if (mentionsPrivateEvidence([title, description, ...(rules ?? [])].join(" "))) {
    add("warning", "verifiability.private", "description", "The market seems to depend on private evidence (messages, chats, inboxes). It must resolve from public online evidence; reshape it to a public proxy.");
  }

  // ── resolution date and mode ──────────────────────────────────────────────────
  const modeRaw = str(spec.resolutionMode);
  const mode = modeRaw || (kind === "tweet_proxy" ? "event_before_deadline" : "not_before_date");
  if (!(RESOLUTION_MODES as readonly string[]).includes(mode)) {
    add("error", "mode.invalid", "resolutionMode", `resolutionMode must be one of: ${RESOLUTION_MODES.join(", ")}.`);
  }
  const dateRaw = str(spec.resolutionDate) || str(spec.earliestResolutionDate);
  const when = dateRaw ? parseIsoWhen(dateRaw) : null;
  if (!dateRaw) {
    add("error", "date.required", "resolutionDate", "A resolution date is required.");
  } else if (!when) {
    add("error", "date.invalid", "resolutionDate", "Use an ISO date (YYYY-MM-DD) or datetime (YYYY-MM-DDTHH:MM:SSZ).");
  } else {
    const today = utcDay(now);
    const day = utcDay(when.date);
    if (day < today) {
      add("error", "date.past", "resolutionDate", `The resolution date ${dateRaw} is in the past (today is ${today} UTC).`);
    } else if (when.date.getTime() <= now.getTime()) {
      add("warning", "date.now", "resolutionDate", "The resolution date has already passed today: the market can be resolved immediately.");
    }
    if (!when.dateOnly && !when.hasZone) {
      add("info", "date.no_zone", "resolutionDate", "A datetime without a zone is read as UTC.");
    }
    const eventDate = latestEventDate([title, description, ...(rules ?? [])]);
    if (eventDate && mode === "not_before_date" && day <= eventDate) {
      add("error", "date.before_event", "resolutionDate", `Resolution must open after the event date (${eventDate}); results are published afterwards.`);
    }
    if (eventDate && mode === "event_before_deadline" && day < eventDate) {
      add("warning", "date.deadline_before_event", "resolutionDate", `The deadline is before the event date named in the text (${eventDate}).`);
    }
  }

  const outcomeKeys = new Set((outcomes ?? []).map((o) => o.toLowerCase()));
  const noEvent = str(spec.noEventOutcome);
  if (noEvent && !outcomeKeys.has(noEvent.toLowerCase())) {
    add("error", "no_event.not_outcome", "noEventOutcome", "The no-event outcome must be one of the outcomes.");
  }
  if (mode === "event_before_deadline" && !noEvent) {
    if (kind === "web") {
      add("error", "no_event.required", "noEventOutcome", 'An "event before deadline" market needs a no-event outcome (the answer when the event did not happen by the deadline).');
    } else {
      add("warning", "no_event.missing", "noEventOutcome", "Set a no-event outcome so the market can settle when no qualifying post appears by the deadline.");
    }
  }

  // ── sources by kind ───────────────────────────────────────────────────────────
  const domains = strList(spec.dataSourceDomains);
  const urls = strList(spec.resolutionURLs);
  if (domains === null) add("error", "sources.type", "dataSourceDomains", "dataSourceDomains must be a list of domains.");
  if (urls === null) add("error", "sources.type", "resolutionURLs", "resolutionURLs must be a list of URLs.");
  const domainList = (domains ?? []).filter(Boolean);
  const urlList = (urls ?? []).filter(Boolean);

  if (kind === "web") {
    if (domainList.length === 0 && urlList.length === 0) {
      add("error", "sources.missing", "dataSourceDomains", "Add source domains or fixed resolution URLs.");
    }
    if (domainList.length > 0 && urlList.length > 0) {
      add("error", "sources.both", "resolutionURLs", "Use domains or fixed URLs, not both.");
    }
    if (urlList.length > MAX_SOURCE_URLS) add("error", "sources.too_many_urls", "resolutionURLs", `Use at most ${MAX_SOURCE_URLS} resolution URLs.`);
    if (domainList.length > MAX_DOMAINS) add("error", "sources.too_many_domains", "dataSourceDomains", `Use at most ${MAX_DOMAINS} domains.`);

    domainList.forEach((raw, index) => {
      const path = `dataSourceDomains.${index}`;
      const host = normalizeDomain(raw);
      if (!host || (!isValidDomain(host) && !isPrivateHost(host))) {
        add("error", "sources.domain_invalid", path, `"${raw}" is not a domain.`);
        return;
      }
      checkHost(host, path);
    });
    urlList.forEach((raw, index) => {
      const path = `resolutionURLs.${index}`;
      const url = parseHttpUrl(raw);
      if (!url) {
        add("error", "sources.url_invalid", path, `"${raw}" is not an http(s) URL.`);
        return;
      }
      checkHost(url.hostname.toLowerCase().replace(/^www\./, ""), path);
      if (urlDepth(url) === 0) {
        add("warning", "sources.shallow_url", path, `${raw} is a homepage. Point at the deepest stable page that will show the final result.`);
      }
    });
    if (urlList.length === 0 && domainList.length > 0 && domainList.length < RECOMMENDED_MIN_DOMAINS) {
      add("info", "sources.few_domains", "dataSourceDomains", `${RECOMMENDED_MIN_DOMAINS}–${RECOMMENDED_MAX_DOMAINS} strong primary domains give resolution more places to find the result (one excellent official source is also fine).`);
    }
    if (domainList.length > RECOMMENDED_MAX_DOMAINS) {
      add("warning", "sources.many_domains", "dataSourceDomains", `Prefer ${RECOMMENDED_MIN_DOMAINS}–${RECOMMENDED_MAX_DOMAINS} primary sources over a long list of weak mirrors.`);
    }
  }

  if (kind === "tweet_proxy") {
    if (domainList.length > 0 || urlList.length > 0) {
      add("error", "tweet.web_sources", "dataSourceDomains", "A tweet market reads one post through the evidence proxy; remove the web domains and URLs.");
    }
    const handle = str(spec.targetHandle).replace(/^@/, "");
    if (!HANDLE_RE.test(handle)) add("error", "tweet.handle_invalid", "targetHandle", "Use the account handle: 1–15 letters, digits or underscores (a leading @ is fine).");
    const proxy = str(spec.evidenceProxyUrl);
    if (!proxy.startsWith("https://") || !proxy.includes("{url}") || !parseHttpUrl(proxy.replace("{url}", "x"))) {
      add("error", "tweet.proxy_invalid", "evidenceProxyUrl", "The evidence proxy must be an https:// URL template containing {url}.");
    }
    const sentinel = str(spec.noEventSentinel);
    if (sentinel) {
      if (/^https?:\/\//i.test(sentinel)) add("error", "tweet.sentinel_url", "noEventSentinel", "The no-event sentinel must not be a URL.");
      if (sentinel.length > MAX_SENTINEL) add("error", "tweet.sentinel_long", "noEventSentinel", `The no-event sentinel is limited to ${MAX_SENTINEL} characters.`);
      if (!noEvent) add("error", "tweet.sentinel_needs_no_event", "noEventSentinel", "A no-event sentinel needs a no-event outcome.");
    }
    if (spec.anchorRequired !== undefined && typeof spec.anchorRequired !== "boolean") {
      add("error", "tweet.anchor_type", "anchorRequired", "anchorRequired must be true or false.");
    }
    if (requestsUnsupportedTweetScope([title, description, ...(rules ?? [])].join("\n"))) {
      add("error", "tweet.scope", "rules", "Only original posts can be judged. Replies, reposts, quote posts and generic account activity cannot count.");
    }
  }

  // ── resolve policy, void, refund ──────────────────────────────────────────────
  const policy = str(spec.resolvePolicy) || "owner";
  if (!(RESOLVE_POLICIES as readonly string[]).includes(policy)) {
    add("error", "policy.invalid", "resolvePolicy", `resolvePolicy must be one of: ${RESOLVE_POLICIES.join(", ")}.`);
  }
  const resolvers = strList(spec.resolvers);
  if (resolvers === null) add("error", "policy.resolvers_type", "resolvers", "resolvers must be a list of addresses.");
  const resolverList = (resolvers ?? []).filter(Boolean);
  if (resolverList.length > MAX_RESOLVERS) add("error", "policy.too_many_resolvers", "resolvers", `Use at most ${MAX_RESOLVERS} resolvers.`);
  resolverList.forEach((address, index) => {
    if (!ADDRESS_RE.test(address)) add("error", "policy.resolver_invalid", `resolvers.${index}`, `"${address}" is not a 0x address.`);
  });
  if (policy === "allowlist" && resolverList.length === 0) {
    add("error", "policy.resolvers_required", "resolvers", "The allowlist policy needs at least one resolver address.");
  }

  const grace = seconds(spec.graceSeconds);
  const voidDelay = seconds(spec.voidDelaySeconds);
  const refundAfter = seconds(spec.refundAfterSeconds);
  for (const [value, path] of [[grace, "graceSeconds"], [voidDelay, "voidDelaySeconds"], [refundAfter, "refundAfterSeconds"]] as const) {
    if (value === null || value < 0 || value > MAX_SECONDS) add("error", "seconds.range", path, `${path} must be a whole number of seconds between 0 and 10 years.`);
  }
  if (policy === "anyone_after_grace" && !(grace && grace > 0)) {
    add("error", "policy.grace_required", "graceSeconds", "The anyone-after-grace policy needs a grace period.");
  }
  const allowVoid = spec.allowAdminVoid;
  if (allowVoid !== undefined && typeof allowVoid !== "boolean") add("error", "void.type", "allowAdminVoid", "allowAdminVoid must be true or false.");
  if (allowVoid === true && !(voidDelay && voidDelay > 0)) {
    add("error", "void.delay_required", "voidDelaySeconds", "Owner void needs an announcement delay, so participants see it coming.");
  }
  if (!(refundAfter && refundAfter > 0) && allowVoid !== true) {
    add("warning", "refund.none", "refundAfterSeconds", "Without a refund window or owner void, a market that stays undetermined never ends. Set a refund window.");
  }
  if (policy === "owner") {
    add("info", "policy.owner_only", "resolvePolicy", "Only the creating wallet can resolve. Pick allowlist, anyone, or anyone after a grace period to let others resolve.");
  }

  return summarize(issues);

  function checkHost(host: string, path: string) {
    if (isPrivateHost(host)) {
      add("error", "sources.private_host", path, `${host} is a local or IP address; validators read public sites only.`);
      return;
    }
    const denied = deniedRoot(host, denyList);
    if (denied) {
      add("error", "sources.denied", path, denied === "x.com" || denied === "twitter.com"
        ? `${host} pages do not render for validators. Use the tweet_proxy kind for posts on X.`
        : `${host} is on the source deny-list.`);
      return;
    }
    const entry = options.catalog?.(host);
    if (entry?.status === "blocked") {
      add("warning", "sources.catalog_blocked", path, `The source catalogue marks ${host} as unreachable for validators. Replace it.`);
    } else if (entry?.status === "alt") {
      add("warning", "sources.catalog_reroute", path, `The source catalogue marks ${host} as blocked; use ${entry.alternative ?? "its listed alternative"} instead.`);
    }
  }
}

function summarize(issues: LintIssue[]): LintResult {
  const errors = issues.filter((i) => i.severity === "error");
  return {
    ok: errors.length === 0,
    issues,
    errors,
    warnings: issues.filter((i) => i.severity === "warning"),
    infos: issues.filter((i) => i.severity === "info"),
  };
}

/** One line per issue, errors first: `ERROR rules.silent_refund (rules): …`. */
export function formatLintReport(result: LintResult): string {
  if (result.issues.length === 0) return "OK";
  return [...result.errors, ...result.warnings, ...result.infos]
    .map((i) => `${i.severity.toUpperCase()} ${i.code}${i.path ? ` (${i.path})` : ""}: ${i.message}`)
    .join("\n");
}

// Silent-refund and scope checks: deterministic regexes over the market's own wording.

function normalize(value: string): string {
  return value.toLowerCase().replace(/\s+/g, " ").trim();
}

function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

const FAILURE = "(?:unavailable|inaccessible|down|offline|fails?|failed|failure|errors?|unreachable|cannot be (?:read|reached|accessed|loaded|verified|determined)|can't be (?:read|reached|accessed|verified|determined)|is ambiguous|ambiguous|unclear|blocked|paywalled)";
const RESOLVES = "(?:resolves?|resolved|settles?|settled|counts?|defaults?|is treated|will be treated|pays? out|goes)";

/**
 * True when the text maps a source failure (outage, ambiguity, "cannot determine") to the
 * given outcome. That pays one side for the oracle's inability to read the source: the
 * "silent refund" failure. Source failure must leave the market UNDETERMINED (refund).
 */
export function mapsSourceFailureToOutcome(text: string, outcome: string): boolean {
  const body = normalize(text);
  const label = normalize(outcome);
  if (!body || !label) return false;
  const o = `(?:"|'|“)?${escapeRegExp(label)}(?:"|'|”)?`;
  const sentence = "[^.;:!?\\n]*";
  const patterns = [
    // "No if the result cannot be determined", "No when the source is unavailable"
    new RegExp(`\\b${o}\\b${sentence}(?:if|when|whenever|should|in case)${sentence}(?:source|evidence|data|page|site|result|answer|outcome)${sentence}${FAILURE}`),
    new RegExp(`\\b${o}\\b${sentence}(?:cannot|can't|unable to|impossible to|not possible to)${sentence}(?:determin|verif|prove|read|find|confirm|access)`),
    // "If the source is unavailable, the market resolves No"
    new RegExp(`(?:source|evidence|data|page|site|result|answer|website)${sentence}${FAILURE}${sentence}${RESOLVES}${sentence}(?:as|to|in favou?r of)?\\s*${o}(?:\\b|$)`),
    new RegExp(`(?:cannot|can't|unable to|impossible to)\\s+(?:be\\s+)?(?:determin|verif|confirm|read|find)\\w*${sentence}${RESOLVES}${sentence}(?:as|to|in favou?r of)?\\s*${o}(?:\\b|$)`),
  ];
  return patterns.some((pattern) => pattern.test(body));
}

const SCOPE_TERMS = /\b(?:repl(?:y|ies)|reposts?|retweets?|quote\s+(?:posts?|tweets?))\b/i;
const SCOPE_INCLUDE = /\b(?:include|includes|including|allow|allows|allowing)\b[^.!?\n]*(?:repl(?:y|ies)|reposts?|retweets?|quote\s+(?:posts?|tweets?))/i;
const SCOPE_COUNT = /\bcounts?\b|\bcounting\b|\bqualif(?:y|ies|ying)\b|\bincluded\b|\ballowed\b/i;
const SCOPE_NEGATION = /\b(?:do not|don't|does not|doesn't|not|never)\s+(?:also\s+)?(?:counts?|qualify|qualifies)\b|\bexclud(?:e|es|ing|ed)\b|\bnot\s+included\b|\bnot\s+allowed\b|\bignored?\b|\b(?:do|does)\s+not\s*$|\b(?:don't|doesn't)\s*$|\bonly\s+(?:the\s+account's\s+)?original\b/i;
const GENERIC_ACTIVITY = /\b(?:any|all)\s+(?:x|twitter)\s+activity\b|\bx\s+activity\s+of\s+any\s+kind\b/i;

/**
 * True when tweet-market text counts replies, reposts, quote posts or generic account
 * activity. The tweet_proxy kind reads one original post per attempt; those scopes cannot be
 * judged from it.
 */
export function requestsUnsupportedTweetScope(text: string): boolean {
  if (GENERIC_ACTIVITY.test(text) || SCOPE_INCLUDE.test(text)) {
    // "including replies" inside an exclusion ("excluding replies, including quote posts") is
    // still an inclusion; only a negated sentence is safe.
    const inclusion = text.split(/[.!?\n]+/).some((segment) => (GENERIC_ACTIVITY.test(segment) || SCOPE_INCLUDE.test(segment)) && !SCOPE_NEGATION.test(segment));
    if (inclusion) return true;
  }
  return text
    .split(/[.!?\n]+/)
    .some((segment) => SCOPE_TERMS.test(segment) && SCOPE_COUNT.test(segment) && !SCOPE_NEGATION.test(segment));
}

const PRIVATE_EVIDENCE = /\b(?:whatsapp|private (?:message|chat|group|channel|account)|direct message|\bdms?\b|text message|sms|my (?:inbox|email|phone)|personal (?:message|email)|telegram (?:chat|group)|in private)\b/i;

/** True when the market depends on evidence the public cannot read. */
export function mentionsPrivateEvidence(text: string): boolean {
  return PRIVATE_EVIDENCE.test(text);
}

const FAILURE_RULE = /\b(?:undetermined|refund|refunded|void|unresolved|cannot be determined|no winner)\b/i;

/** True when some rule tells readers what happens on source failure or ambiguity. */
export function hasFailureRule(texts: string[]): boolean {
  return texts.some((text) => FAILURE_RULE.test(text));
}

export const MARKUP_TAG = /<\/?[a-zA-Z][^>]*>/;

import { describe, expect, it } from "vitest";
import { formatLintReport, lintMarketSpec, mapsSourceFailureToOutcome, requestsUnsupportedTweetScope } from "@/lib/lint";

const NOW = "2027-01-10T12:00:00Z";

const web = {
  kind: "web",
  predictionMarketId: "m-1",
  title: "Who wins the 2027 league final?",
  description: "Resolves from the official final result.",
  potentialOutcomes: ["Team A", "Team B", "Draw or other"],
  rules: ["The official final score decides; extra time counts.", "If no source shows the result, the market stays undetermined and refunds."],
  dataSourceDomains: ["league.example.com", "results.example.org", "stats.example.net"],
  resolutionDate: "2027-07-21",
  resolvePolicy: "anyone",
  refundAfterSeconds: 14 * 86400,
};

const tweet = {
  kind: "tweet_proxy",
  title: "Will @example post about a launch before 2027-03-01?",
  description: "Counts the account's next original post only.",
  potentialOutcomes: ["Yes", "No"],
  rules: ["Yes if an original post announces a launch; replies, reposts and quote posts do not count."],
  resolutionDate: "2027-03-01T00:00:00Z",
  resolutionMode: "event_before_deadline",
  noEventOutcome: "No",
  targetHandle: "@example",
  evidenceProxyUrl: "https://proxy.example/api/post?url={url}",
  resolvePolicy: "owner",
  allowAdminVoid: true,
  voidDelaySeconds: 86400,
};

function codes(spec: unknown, options = {}) {
  return lintMarketSpec(spec, { now: NOW, ...options }).issues.map((i) => i.code);
}

describe("lintMarketSpec: structure", () => {
  it("passes a clean multi-outcome web market", () => {
    const result = lintMarketSpec(web, { now: NOW });
    expect(result.errors).toEqual([]);
    expect(result.ok).toBe(true);
  });

  it("rejects non-objects and missing fields", () => {
    expect(codes(null)).toEqual(["spec.not_object"]);
    const c = codes({});
    expect(c).toEqual(expect.arrayContaining(["title.required", "description.required", "outcomes.count", "rules.required", "date.required", "sources.missing"]));
  });

  it("enforces 2–64 unique, non-reserved outcomes", () => {
    expect(codes({ ...web, potentialOutcomes: ["Yes"] })).toContain("outcomes.count");
    expect(codes({ ...web, potentialOutcomes: Array.from({ length: 65 }, (_, i) => `O${i}`) })).toContain("outcomes.count");
    expect(codes({ ...web, potentialOutcomes: ["Yes", "yes"] })).toContain("outcomes.duplicate");
    expect(codes({ ...web, potentialOutcomes: ["Yes", "undetermined"] })).toContain("outcomes.reserved");
    expect(codes({ ...web, potentialOutcomes: ["Yes", ""] })).toContain("outcomes.empty");
  });

  it("recommends a catch-all outcome for more than two outcomes", () => {
    expect(codes({ ...web, potentialOutcomes: ["A", "B", "C"] })).toContain("outcomes.coverage");
    expect(codes(web)).not.toContain("outcomes.coverage");
    expect(codes({ ...web, potentialOutcomes: ["Yes", "No"] })).not.toContain("outcomes.coverage");
  });
});

describe("lintMarketSpec: dates", () => {
  it("accepts dates and datetimes and rejects malformed or past ones", () => {
    expect(codes({ ...web, resolutionDate: "2027-02-30" })).toContain("date.invalid");
    expect(codes({ ...web, resolutionDate: "07/21/2027" })).toContain("date.invalid");
    expect(codes({ ...web, resolutionDate: "2026-12-31" })).toContain("date.past");
    expect(codes({ ...web, resolutionDate: "2027-07-21T10:00:00" })).toContain("date.no_zone");
    expect(codes({ ...web, resolutionDate: "2027-07-21T10:00:00+02:00" })).not.toContain("date.invalid");
  });

  it("reads the v1 earliestResolutionDate name", () => {
    const { resolutionDate: _drop, ...rest } = web;
    void _drop;
    expect(codes({ ...rest, earliestResolutionDate: "2027-07-21" })).not.toContain("date.required");
  });

  it("requires resolution after an event date named in the text (not_before_date)", () => {
    const spec = { ...web, title: "Will Team A win on 2027-07-21?", resolutionDate: "2027-07-21" };
    expect(codes(spec)).toContain("date.before_event");
    expect(codes({ ...spec, resolutionDate: "2027-07-22" })).not.toContain("date.before_event");
  });
});

describe("lintMarketSpec: sources", () => {
  it("needs domains XOR URLs for web markets", () => {
    expect(codes({ ...web, dataSourceDomains: [] })).toContain("sources.missing");
    expect(codes({ ...web, resolutionURLs: ["https://league.example.com/final"] })).toContain("sources.both");
  });

  it("checks URL shape, depth and count", () => {
    const urls = { ...web, dataSourceDomains: [], resolutionURLs: ["ftp://x.example.com/a", "https://league.example.com/"] };
    const c = codes(urls);
    expect(c).toContain("sources.url_invalid");
    expect(c).toContain("sources.shallow_url");
    expect(codes({ ...web, dataSourceDomains: [], resolutionURLs: Array.from({ length: 11 }, (_, i) => `https://e.example.com/${i}`) })).toContain("sources.too_many_urls");
  });

  it("applies the deny-list to roots and subdomains, and it is configurable", () => {
    expect(codes({ ...web, dataSourceDomains: ["mobile.twitter.com"] })).toContain("sources.denied");
    expect(codes({ ...web, dataSourceDomains: ["x.com"] })).toContain("sources.denied");
    expect(codes({ ...web, dataSourceDomains: ["x.com"] }, { denyList: [] })).not.toContain("sources.denied");
    expect(codes({ ...web, dataSourceDomains: ["en.wikipedia.org"] }, { denyList: ["wikipedia.org"] })).toContain("sources.denied");
  });

  it("refuses local and IP hosts", () => {
    expect(codes({ ...web, dataSourceDomains: ["localhost"] })).toContain("sources.private_host");
    expect(codes({ ...web, dataSourceDomains: [], resolutionURLs: ["http://10.0.0.1/x"] })).toContain("sources.private_host");
  });

  it("uses the source catalogue when given", () => {
    const catalog = (host: string) =>
      host === "blocked.example.com" ? { status: "blocked" as const } : host === "alt.example.com" ? { status: "alt" as const, alternative: "api.alt.example.com" } : undefined;
    expect(codes({ ...web, dataSourceDomains: ["blocked.example.com"] }, { catalog })).toContain("sources.catalog_blocked");
    expect(codes({ ...web, dataSourceDomains: ["alt.example.com"] }, { catalog })).toContain("sources.catalog_reroute");
  });

  it("suggests 3–5 primary domains", () => {
    expect(codes({ ...web, dataSourceDomains: ["league.example.com"] })).toContain("sources.few_domains");
    expect(codes({ ...web, dataSourceDomains: ["a.example.com", "b.example.com", "c.example.com", "d.example.com", "e.example.com", "f.example.com"] })).toContain("sources.many_domains");
  });
});

describe("lintMarketSpec: silent refund", () => {
  it("rejects wording that pays a side on source failure", () => {
    for (const rule of [
      "Resolves No if the result cannot be determined.",
      "If the source is unavailable, the market resolves to No.",
      "No if the official page is down on the resolution date.",
      'If the data cannot be verified, it settles as "No".',
    ]) {
      expect(codes({ ...web, potentialOutcomes: ["Yes", "No"], rules: [rule] }), rule).toContain("rules.silent_refund");
    }
  });

  it("accepts a no-event outcome and undetermined wording", () => {
    for (const rule of [
      "No qualifying result by the date resolves No.",
      "If the source is unavailable, the market stays undetermined and refunds.",
      "Resolves Yes if the official page shows Team A as the winner, otherwise No.",
    ]) {
      expect(codes({ ...web, potentialOutcomes: ["Yes", "No"], rules: [rule] }), rule).not.toContain("rules.silent_refund");
    }
  });

  it("checks every outcome, not only the second", () => {
    expect(mapsSourceFailureToOutcome("Team B wins if the source is unavailable", "Team B")).toBe(true);
    expect(mapsSourceFailureToOutcome("Team B wins if the source shows a Team B goal", "Team B")).toBe(false);
  });

  it("flags private evidence", () => {
    expect(codes({ ...web, description: "Resolves from a WhatsApp message I receive." })).toContain("verifiability.private");
  });
});

describe("lintMarketSpec: modes and tweets", () => {
  it("requires a no-event outcome for web event_before_deadline", () => {
    expect(codes({ ...web, resolutionMode: "event_before_deadline" })).toContain("no_event.required");
    expect(codes({ ...web, resolutionMode: "event_before_deadline", noEventOutcome: "Draw or other" })).not.toContain("no_event.required");
    expect(codes({ ...web, noEventOutcome: "Nobody" })).toContain("no_event.not_outcome");
    expect(codes({ ...web, resolutionMode: "later" })).toContain("mode.invalid");
  });

  it("passes a clean tweet market", () => {
    const result = lintMarketSpec(tweet, { now: NOW });
    expect(result.errors).toEqual([]);
  });

  it("checks the tweet handle, proxy, sentinel and scope", () => {
    expect(codes({ ...tweet, targetHandle: "not a handle" })).toContain("tweet.handle_invalid");
    expect(codes({ ...tweet, evidenceProxyUrl: "http://proxy.example/{url}" })).toContain("tweet.proxy_invalid");
    expect(codes({ ...tweet, evidenceProxyUrl: "https://proxy.example/post" })).toContain("tweet.proxy_invalid");
    expect(codes({ ...tweet, noEventSentinel: "https://x.com" })).toContain("tweet.sentinel_url");
    expect(codes({ ...tweet, noEventSentinel: "no-event", noEventOutcome: "" })).toContain("tweet.sentinel_needs_no_event");
    expect(codes({ ...tweet, dataSourceDomains: ["example.com"] })).toContain("tweet.web_sources");
    expect(codes({ ...tweet, rules: ["Replies count as qualifying posts."] })).toContain("tweet.scope");
    expect(codes({ ...tweet, rules: ["Any X activity of any kind counts."] })).toContain("tweet.scope");
  });

  it("detects reply/repost scope only when it is counted", () => {
    expect(requestsUnsupportedTweetScope("Replies and reposts do not count.")).toBe(false);
    expect(requestsUnsupportedTweetScope("Excluding replies.")).toBe(false);
    expect(requestsUnsupportedTweetScope("Only original posts count; replies, reposts and quote posts do not.")).toBe(false);
    expect(requestsUnsupportedTweetScope("Quote posts count.")).toBe(true);
    expect(requestsUnsupportedTweetScope("Including replies.")).toBe(true);
  });
});

describe("lintMarketSpec: policy, void, refund", () => {
  it("validates policy parameters", () => {
    expect(codes({ ...web, resolvePolicy: "everyone" })).toContain("policy.invalid");
    expect(codes({ ...web, resolvePolicy: "allowlist" })).toContain("policy.resolvers_required");
    expect(codes({ ...web, resolvePolicy: "allowlist", resolvers: ["0x123"] })).toContain("policy.resolver_invalid");
    expect(codes({ ...web, resolvePolicy: "allowlist", resolvers: ["0x1111111111111111111111111111111111111111"] })).not.toContain("policy.resolvers_required");
    expect(codes({ ...web, resolvePolicy: "anyone_after_grace" })).toContain("policy.grace_required");
    expect(codes({ ...web, resolvePolicy: "anyone_after_grace", graceSeconds: 3600 })).not.toContain("policy.grace_required");
    expect(codes({ ...web, resolvePolicy: "owner" })).toContain("policy.owner_only");
  });

  it("validates void and refund settings", () => {
    expect(codes({ ...web, allowAdminVoid: true })).toContain("void.delay_required");
    expect(codes({ ...web, refundAfterSeconds: 0 })).toContain("refund.none");
    expect(codes({ ...web, refundAfterSeconds: -1 })).toContain("seconds.range");
    expect(codes({ ...web, refundAfterSeconds: 11 * 365 * 86400 })).toContain("seconds.range");
    expect(codes({ ...web, refundAfterSeconds: 1.5 })).toContain("seconds.range");
  });

  it("formats a report", () => {
    const report = formatLintReport(lintMarketSpec({ ...web, potentialOutcomes: ["Yes"] }, { now: NOW }));
    expect(report).toMatch(/^ERROR outcomes.count \(potentialOutcomes\)/);
    expect(formatLintReport(lintMarketSpec({ ...web, rules: ["x undetermined"], dataSourceDomains: ["a.example.com", "b.example.com", "c.example.com"] }, { now: NOW }))).toBe("OK");
  });
});

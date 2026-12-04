import { describe, expect, it } from "vitest";
import {
  DEFAULT_REFUND_AFTER_SECONDS,
  evaluateOracleConfig,
  oracleConfigToCreateParams,
  oracleConfigToSpec,
  parseOracleConfig,
  parseOracleDraft,
  sourceCheckClaim,
} from "@/lib/oracle-config";

const validConfig = {
  predictionMarketId: "42",
  title: "Will Team A win the 2099 final?",
  description: "Resolves based on the official final score.",
  potentialOutcomes: ["Yes", "No"],
  rules: ["Use the official league result after full time."],
  dataSourceDomains: ["www.League.example.com"],
  resolutionURLs: [],
  resolutionDate: "2099-06-01",
};

const tweetConfig = {
  kind: "tweet_proxy",
  title: "Will @example post about a launch?",
  description: "Counts original posts only.",
  potentialOutcomes: ["Yes", "No"],
  rules: ["Yes if an original post announces a launch; replies do not count."],
  resolutionDate: "2099-03-01T00:00:00Z",
  noEventOutcome: "No",
  targetHandle: "@example",
  evidenceProxyUrl: "https://proxy.example/api/post?url={url}",
};

describe("oracle config validation", () => {
  it("accepts a canonical config with v2 defaults", () => {
    const parsed = parseOracleConfig(validConfig);
    expect(parsed.success).toBe(true);
    if (!parsed.success) return;
    expect(parsed.data.kind).toBe("web");
    expect(parsed.data.resolutionMode).toBe("not_before_date");
    expect(parsed.data.resolvePolicy).toBe("anyone");
    expect(parsed.data.refundAfterSeconds).toBe(DEFAULT_REFUND_AFTER_SECONDS);
  });

  it("maps v1 earliestResolutionDate", () => {
    const { resolutionDate, ...v1 } = validConfig;
    const parsed = parseOracleConfig({ ...v1, earliestResolutionDate: resolutionDate });
    expect(parsed.success).toBe(true);
    if (parsed.success) expect(parsed.data.resolutionDate).toBe(resolutionDate);
  });

  it("allows more than two outcomes (up to 64)", () => {
    expect(parseOracleConfig({ ...validConfig, potentialOutcomes: ["A", "B", "C", "Other"] }).success).toBe(true);
    expect(parseOracleConfig({ ...validConfig, potentialOutcomes: ["A"] }).success).toBe(false);
    expect(parseOracleConfig({ ...validConfig, potentialOutcomes: ["A", "a"] }).success).toBe(false);
  });

  it("requires exactly one source strategy for web", () => {
    const output = parseOracleConfig({ ...validConfig, resolutionURLs: ["https://league.example.com/result"] });
    expect(output.success).toBe(false);
    if (output.success) return;
    expect(output.error.issues.map((issue) => issue.message).join(" ")).toContain("not both");
  });

  it("rejects silent-refund wording", () => {
    const output = parseOracleConfig({ ...validConfig, rules: ["Resolves No if the source is unavailable."] });
    expect(output.success).toBe(false);
  });

  it("normalizes AI drafts that include domains and URLs by keeping domains", () => {
    const output = evaluateOracleConfig({ ...validConfig, resolutionURLs: ["https://league.example.com/result"] });
    expect(output.status).toBe("valid");
    if (output.status !== "valid") return;
    expect(output.config.resolutionURLs).toEqual([]);
  });

  it("infers tweet_proxy from a handle and returns lint warnings", () => {
    const { kind: _kind, ...rest } = tweetConfig;
    void _kind;
    const output = evaluateOracleConfig({ ...rest, resolvePolicy: "owner", refundAfterSeconds: 0 });
    expect(output.status).toBe("valid");
    expect(output.config?.kind).toBe("tweet_proxy");
    expect(output.config?.resolutionMode).toBe("event_before_deadline");
    expect(output.warnings.join(" ")).toContain("refund window");
  });

  it("rejects invalid dates", () => {
    for (const resolutionDate of ["2026-12-", "26/12/2026", "2026-02-31", "2001-01-01"]) {
      expect(parseOracleConfig({ ...validConfig, resolutionDate }).success, resolutionDate).toBe(false);
    }
    expect(parseOracleConfig({ ...validConfig, resolutionDate: "2099-06-01T18:00:00Z" }).success).toBe(true);
  });

  it("keeps the permissive draft quiet about missing fields", () => {
    expect(parseOracleDraft({}).success).toBe(true);
    expect(parseOracleDraft({ title: "x" }).success).toBe(true);
    const malformed = parseOracleDraft({ resolutionDate: "not-a-date" });
    expect(malformed.success).toBe(false);
    const both = parseOracleDraft({ dataSourceDomains: ["a.example.com"], resolutionURLs: ["https://b.example.com/x"] });
    expect(both.success).toBe(false);
  });
});

describe("create_oracle params", () => {
  it("maps a web config to snake_case params without owner", () => {
    const parsed = parseOracleConfig({ ...validConfig, resolvePolicy: "anyone_after_grace", graceSeconds: 3600, allowAdminVoid: true, voidDelaySeconds: 86400 });
    expect(parsed.success).toBe(true);
    if (!parsed.success) return;
    const { kind, params } = oracleConfigToCreateParams(parsed.data);
    expect(kind).toBe("web");
    expect(params.has("owner")).toBe(false);
    expect(params.get("prediction_market_id")).toBe("42");
    expect(params.get("data_source_domains")).toEqual(["league.example.com"]);
    expect(params.has("resolution_urls")).toBe(false);
    expect(params.get("resolution_date")).toBe("2099-06-01");
    expect(params.get("resolve_policy")).toBe("anyone_after_grace");
    expect(params.get("grace_seconds")).toBe(3600n);
    expect(params.get("allow_admin_void")).toBe(true);
    expect(params.get("void_delay_seconds")).toBe(86400n);
    expect(params.get("refund_after_seconds")).toBe(BigInt(DEFAULT_REFUND_AFTER_SECONDS));
  });

  it("maps a tweet config and generates a market id when blank", () => {
    const parsed = parseOracleConfig(tweetConfig);
    expect(parsed.success).toBe(true);
    if (!parsed.success) return;
    const { kind, params } = oracleConfigToCreateParams(parsed.data);
    expect(kind).toBe("tweet_proxy");
    expect(params.get("target_handle")).toBe("example");
    expect(params.get("evidence_proxy_url")).toBe(tweetConfig.evidenceProxyUrl);
    expect(params.get("no_event_outcome")).toBe("No");
    expect(params.has("data_source_domains")).toBe(false);
    expect(String(params.get("prediction_market_id"))).toMatch(/^io-/);
  });

  it("exports a kind-specific spec and a SourceCheck claim", () => {
    const parsed = parseOracleConfig(validConfig);
    if (!parsed.success) throw new Error("invalid");
    const spec = oracleConfigToSpec(parsed.data);
    expect(spec).not.toHaveProperty("targetHandle");
    expect(sourceCheckClaim(parsed.data)).toContain("Outcomes: Yes / No.");
  });
});

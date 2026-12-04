import { describe, expect, it } from "vitest";
import {
  normalizeOracle,
  OUTCOME_CODE_VOID,
  outcomeCodeLabel,
  parseAnalysis,
  parseRevert,
  resolvePermission,
  statusInfo,
  timeRule,
} from "@/lib/oracle-state";

const OWNER = "0xAAaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const RESOLVER = "0xbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
const OTHER = "0xcccccccccccccccccccccccccccccccccccccccc";
const ADDRESS = "0x1111111111111111111111111111111111111111";

function oracle(extra: Record<string, unknown> = {}) {
  return normalizeOracle(ADDRESS, new Map<string, unknown>(Object.entries({
    contract_version: "2.0.0",
    kind: "web",
    owner: OWNER,
    resolve_policy: "owner",
    resolvers: [RESOLVER],
    grace_seconds: 86400n,
    resolution_date: "2027-01-01",
    status: "Active",
    outcome_code: 0n,
    potential_outcomes: ["Yes", "No"],
    ...extra,
  })));
}

describe("normalizeOracle", () => {
  it("reads a Map from genlayer-js, bigints and the v1 date name", () => {
    const o = normalizeOracle(ADDRESS, new Map<string, unknown>([["earliest_resolution_date", "2027-01-01"], ["grace_seconds", 5n], ["outcome_code", OUTCOME_CODE_VOID]]));
    expect(o.resolution_date).toBe("2027-01-01");
    expect(o.grace_seconds).toBe(5);
    expect(o.outcome_code).toBe(OUTCOME_CODE_VOID.toString());
    expect(o.resolve_policy).toBe("anyone"); // v1 oracles (no contract_version) let anyone resolve
  });

  it("labels outcome codes", () => {
    expect(outcomeCodeLabel(oracle({ outcome_code: 0n }))).toBe("0 (pending)");
    expect(outcomeCodeLabel(oracle({ outcome_code: 2n }))).toBe("2 (No)");
    expect(outcomeCodeLabel(oracle({ outcome_code: OUTCOME_CODE_VOID }))).toContain("void");
  });
});

describe("parseAnalysis", () => {
  it("parses v2 JSON and keeps v1 free text", () => {
    expect(parseAnalysis('{"outcome":"Yes","reasoning":"r","relevant_sources":["https://a"]}')).toEqual({
      outcome: "Yes", reasoning: "r", relevantSources: ["https://a"], evidence: undefined, held: undefined, raw: undefined,
    });
    expect(parseAnalysis("plain text")).toEqual({ raw: "plain text" });
    expect(parseAnalysis("")).toBeNull();
  });
});

describe("status and time rule", () => {
  it("maps statuses; Error is retryable, Void is final", () => {
    expect(statusInfo({ status: "Error" })).toMatchObject({ kind: "error", final: false, retryable: true });
    expect(statusInfo({ status: "Void" })).toMatchObject({ kind: "void", final: true });
    expect(statusInfo({ status: "Resolved" })).toMatchObject({ final: true });
    expect(statusInfo({ status: "Active", deploying: true }).kind).toBe("deploying");
  });

  it("locks not_before_date until the date, never event_before_deadline", () => {
    const before = Date.parse("2026-12-31T23:00:00Z");
    expect(timeRule({ resolution_date: "2027-01-01", resolution_mode: "not_before_date" }, before).locked).toBe(true);
    expect(timeRule({ resolution_date: "2027-01-01", resolution_mode: "event_before_deadline" }, before)).toMatchObject({ locked: false, deadlinePassed: false });
  });
});

describe("resolvePermission", () => {
  const now = Date.parse("2027-01-01T12:00:00Z");
  it("owner policy: only the owner (case-insensitive)", () => {
    expect(resolvePermission(oracle(), OWNER.toLowerCase(), now).allowed).toBe(true);
    expect(resolvePermission(oracle(), RESOLVER, now).allowed).toBe(false);
    expect(resolvePermission(oracle(), undefined, now).allowed).toBe(false);
  });
  it("allowlist and anyone", () => {
    expect(resolvePermission(oracle({ resolve_policy: "allowlist" }), RESOLVER, now).allowed).toBe(true);
    expect(resolvePermission(oracle({ resolve_policy: "allowlist" }), OTHER, now).allowed).toBe(false);
    expect(resolvePermission(oracle({ resolve_policy: "anyone" }), undefined, now).allowed).toBe(true);
  });
  it("anyone_after_grace opens to all after date + grace", () => {
    const o = oracle({ resolve_policy: "anyone_after_grace" });
    expect(resolvePermission(o, RESOLVER, now).allowed).toBe(true);
    expect(resolvePermission(o, OTHER, now).allowed).toBe(false);
    expect(resolvePermission(o, OTHER, Date.parse("2027-01-02T00:00:00Z")).allowed).toBe(true);
  });
  it("nobody resolves a final oracle", () => {
    expect(resolvePermission(oracle({ status: "Resolved", resolve_policy: "anyone" }), OWNER, now).allowed).toBe(false);
  });
});

describe("parseRevert", () => {
  it("maps tags to user messages", () => {
    expect(parseRevert(new Error("execution reverted: [TRANSIENT] page rendered empty")).tag).toBe("TRANSIENT");
    expect(parseRevert(new Error("[TRANSIENT] page rendered empty")).retryable).toBe(true);
    expect(parseRevert("[EXPECTED] Cannot resolve before the resolution date.").message).toBe("Cannot resolve before the resolution date.");
    expect(parseRevert("[EXPECTED] unauthorized").message).toBe("This wallet may not resolve this oracle.");
    expect(parseRevert("boom").tag).toBeUndefined();
  });
});

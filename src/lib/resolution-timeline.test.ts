import { describe, expect, it } from "vitest";
import { buildResolutionSummary } from "@/lib/resolution-timeline";
import { normalizeOracle } from "@/lib/oracle-state";

const ADDRESS = "0x1111111111111111111111111111111111111111";
const NOW = Date.parse("2027-02-01T00:00:00Z");

function oracle(extra: Record<string, unknown> = {}) {
  return normalizeOracle(ADDRESS, {
    contract_version: "2.0.0",
    kind: "web",
    title: "Who wins?",
    potential_outcomes: ["A", "B", "Other"],
    rules: ["r"],
    data_source_domains: ["example.com"],
    resolution_urls: [],
    resolution_date: "2027-01-15",
    resolution_mode: "not_before_date",
    status: "Active",
    outcome: "",
    analysis: "",
    attempts: [],
    refund_after_seconds: 14n * 86400n,
    ...extra,
  });
}

describe("buildResolutionSummary", () => {
  it("summarizes an active oracle with no attempts", () => {
    const summary = buildResolutionSummary(oracle(), NOW);
    expect(summary.status).toBe("active");
    expect(summary.attempts).toEqual([]);
    expect(summary.locked).toBe(false);
    expect(summary.sources).toEqual([{ kind: "domain", value: "example.com" }]);
    expect(summary.refund?.expiresAt).toBe("2027-01-29T00:00:00.000Z");
    expect(summary.refund?.expirable).toBe(true);
  });

  it("locks a not_before_date oracle until its date", () => {
    const summary = buildResolutionSummary(oracle({ resolution_date: "2027-03-01" }), NOW);
    expect(summary.locked).toBe(true);
    expect(summary.opensAt).toBe("2027-03-01T00:00:00.000Z");
  });

  it("orders attempts newest first and reads analysis JSON", () => {
    const attempts = [
      { attempt_key: "auto:1", evidence_url: "https://example.com/a", source_url: "https://example.com/a", outcome: "UNDETERMINED", status: "undetermined", analysis: JSON.stringify({ outcome: "UNDETERMINED", reasoning: "Not yet." }), recorded_at: "2027-01-16T00:00:00Z", caller: "0xabc" },
      { attempt_key: "k2", evidence_url: "https://example.com/b", source_url: "https://example.com/b", outcome: "A", status: "resolved", analysis: JSON.stringify({ outcome: "A", reasoning: "A won.", relevant_sources: ["https://example.com/b"] }), recorded_at: "2027-01-17T00:00:00Z", caller: "0xabc" },
    ];
    const summary = buildResolutionSummary(
      oracle({ status: "Resolved", outcome: "A", attempts, analysis: attempts[1].analysis, resolved_at: "2027-01-17T00:00:00Z" }),
      NOW,
    );
    expect(summary.status).toBe("resolved");
    expect(summary.outcome).toBe("A");
    expect(summary.consensusReasoning).toBe("A won.");
    expect(summary.attempts.map((a) => a.attemptKey)).toEqual(["k2", "auto:1"]);
    expect(summary.attempts[0].sources).toEqual(["https://example.com/b"]);
    expect(summary.refund?.expirable).toBe(false);
  });

  it("treats Error as retryable and flags held no-event verdicts", () => {
    const attempts = [{ attempt_key: "auto:1", outcome: "UNDETERMINED", status: "undetermined", analysis: JSON.stringify({ outcome: "No", reasoning: "Not yet", held: "no_event_outcome before the deadline is held as UNDETERMINED" }) }];
    const summary = buildResolutionSummary(oracle({ status: "Error", attempts }), NOW);
    expect(summary.status).toBe("error");
    expect(summary.attempts[0].held).toBe(true);
  });

  it("shows void state and a pending void", () => {
    expect(buildResolutionSummary(oracle({ status: "Void", void_kind: "expired" }), NOW).status).toBe("void");
    const pending = buildResolutionSummary(oracle({ void_announced_at: "2027-01-31T00:00:00Z", void_executable_at: "2027-02-02T00:00:00Z", void_reason: "Event cancelled" }), NOW);
    expect(pending.pendingVoid).toEqual({ executableAt: "2027-02-02T00:00:00.000Z", executable: false, reason: "Event cancelled" });
  });
});

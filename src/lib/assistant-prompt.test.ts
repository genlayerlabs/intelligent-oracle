import { describe, expect, it } from "vitest";
import { buildInitialPrompt } from "@/lib/assistant-prompt";

describe("assistant prompt", () => {
  const prompt = buildInitialPrompt({ today: new Date("2027-01-10T00:00:00Z") });

  it("carries the drafting rules for v2", () => {
    expect(prompt).toContain("2027-01-10");
    expect(prompt).toContain("silent refund");
    expect(prompt).toContain("2 to 64 mutually exclusive outcomes");
    expect(prompt).toContain("tweet_proxy");
    expect(prompt).toContain("resolvePolicy");
    expect(prompt).not.toMatch(/exactly two outcomes/i);
    expect(prompt).not.toContain("earliestResolutionDate");
  });

  it("uses a configured evidence proxy or asks for one", () => {
    expect(prompt).toContain("No default evidence proxy is configured");
    expect(buildInitialPrompt({ evidenceProxyUrl: "https://proxy.example/p?url={url}" })).toContain('Use evidenceProxyUrl "https://proxy.example/p?url={url}"');
  });
});

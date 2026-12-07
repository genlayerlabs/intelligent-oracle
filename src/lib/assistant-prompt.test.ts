import { describe, expect, it } from "vitest";
import { buildInitialPrompt, editorialSourceDomains } from "@/lib/assistant-prompt";
import { catalogLookup } from "@/lib/sources-catalog";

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

  it("names editorial picks the catalogue marks unreachable", () => {
    expect(editorialSourceDomains()).toContain("espn.com");
    const lookup = catalogLookup({
      generatedAt: "x",
      count: 2,
      sources: [
        { source: "flashscore.com", status: "blocked" },
        { source: "foxsports.com", status: "alt", alternative: "espn.com" },
        { source: "espn.com", status: "direct" },
      ],
    });
    const withCatalog = buildInitialPrompt({ catalogLookup: lookup });
    expect(withCatalog).toContain("flashscore.com (blocked: pick another source)");
    expect(withCatalog).toContain("foxsports.com (use espn.com instead)");
    expect(withCatalog).not.toContain("espn.com (blocked");
    expect(prompt).not.toContain("currently marks these topic picks");
  });
});

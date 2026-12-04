import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { lintMarketSpec } from "@/lib/lint";
import { oracleConfigToCreateParams, parseOracleConfig } from "@/lib/oracle-config";
import { catalogLookup } from "@/lib/sources-catalog";
import { FALLBACK_SOURCES_CATALOG } from "@/lib/sources-catalog.generated";

const dir = join(process.cwd(), "docs/samples");
const now = new Date("2027-01-01T00:00:00Z");
const catalog = catalogLookup(FALLBACK_SOURCES_CATALOG);

describe("docs/samples market specs", () => {
  for (const file of readdirSync(dir).filter((name) => name.endsWith(".json"))) {
    it(`${file} passes the lint with no warnings and maps to create params`, () => {
      const spec = JSON.parse(readFileSync(join(dir, file), "utf8"));
      const lint = lintMarketSpec(spec, { now, catalog });
      expect(lint.errors.map((i) => i.code)).toEqual([]);
      expect(lint.warnings.map((i) => i.code)).toEqual([]);
      const parsed = parseOracleConfig(spec);
      expect(parsed.success).toBe(true);
      if (parsed.success) expect(oracleConfigToCreateParams(parsed.data).params.size).toBeGreaterThan(5);
    });
  }
});

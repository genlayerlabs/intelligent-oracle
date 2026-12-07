import { beforeEach, describe, expect, it, vi } from "vitest";
import type { Address } from "genlayer-js/types";
import { checkV2Factory, needsFactoryCheck, resetFactoryChecks, resolveEffectiveFactory } from "@/lib/factory-check";
import { getNetworkConfig } from "@/lib/genlayer-config";

const V1_FACTORY = "0x4E763eE8012771846270ba88d6eBABeE29a8DD08" as Address;
const V2_FACTORY = "0x1111111111111111111111111111111111111111" as Address;
const PRODUCTION_ENV = { NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: V1_FACTORY, NEXT_PUBLIC_GENLAYER_RPC_URL: "https://studio.genlayer.com/api" };

// v1 factories have no get_oracle_count: Studio answers "execution failed".
const v1Error = () => Promise.reject(new Error("Missing or invalid parameters. Details: execution failed"));

describe("v2 factory check", () => {
  beforeEach(() => {
    resetFactoryChecks();
    vi.spyOn(console, "warn").mockImplementation(() => undefined);
  });

  it("checks only legacy-alias factories that differ from the published one", () => {
    expect(needsFactoryCheck(getNetworkConfig("studionet", PRODUCTION_ENV))).toBe(true);
    expect(needsFactoryCheck(getNetworkConfig("testnetBradbury", PRODUCTION_ENV))).toBe(false);
    expect(needsFactoryCheck(getNetworkConfig("studionet", {}))).toBe(false);
    expect(needsFactoryCheck(getNetworkConfig("studionet", { NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS: V1_FACTORY }))).toBe(false);
  });

  it("rejects a v1 alias and falls back to the oracle-meta.json factory, with a warning", async () => {
    const studio = getNetworkConfig("studionet", PRODUCTION_ENV);
    const result = await resolveEffectiveFactory(studio, v1Error);
    expect(result).toEqual({ address: studio.metaFactoryAddress, rejected: V1_FACTORY });
    expect(studio.metaFactoryAddress).toBeDefined();
    expect(console.warn).toHaveBeenCalledWith(expect.stringContaining("not an Intelligent Oracle v2 factory"));
  });

  it("keeps a legacy alias that is a v2 factory", async () => {
    const studio = getNetworkConfig("studionet", { NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: V2_FACTORY });
    const probe = vi.fn(async () => 3n);
    expect(await resolveEffectiveFactory(studio, probe)).toEqual({ address: V2_FACTORY });
    expect(probe).toHaveBeenCalledWith(V2_FACTORY);
  });

  it("caches definite verdicts and probes once", async () => {
    const probe = vi.fn(v1Error);
    await checkV2Factory({ id: "studionet" }, V1_FACTORY, probe);
    expect(await checkV2Factory({ id: "studionet" }, V1_FACTORY, probe)).toBe(false);
    expect(probe).toHaveBeenCalledTimes(1);
  });

  it("does not condemn a factory when the RPC gives no answer", async () => {
    vi.useFakeTimers();
    const probe = vi.fn(() => Promise.reject(new Error("HTTP request failed. Status: 429")));
    const pending = resolveEffectiveFactory(getNetworkConfig("studionet", PRODUCTION_ENV), probe);
    await vi.runAllTimersAsync();
    const result = await pending;
    vi.useRealTimers();
    // Uses the published factory for now, without a rejection, and asks again next time.
    expect(result.rejected).toBeUndefined();
    expect(result.address).toBe(getNetworkConfig("studionet", {}).factoryAddress);
    expect(probe.mock.calls.length).toBeGreaterThan(1);
    probe.mockImplementation(async () => Promise.reject(new Error("execution failed")));
    expect(await checkV2Factory({ id: "studionet" }, V1_FACTORY, probe)).toBe(false);
  });
});

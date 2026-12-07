import { describe, expect, it } from "vitest";
import {
  extractOracleAddressFromReceipt,
  extractReturnedAddress,
  getBrowserReadEndpoint,
  getDefaultNetworkId,
  getLegacyTargetNetworkId,
  getNetworkConfig,
  getPrivyAppId,
  getPrivyClientId,
  getSelectableNetworks,
} from "@/lib/genlayer-config";
import { isAllowedProxyMethod } from "@/lib/rpc-proxy";
import oracleMeta from "../../public/oracle-meta.json";

const factoryAddress = "0x1111111111111111111111111111111111111111";
const otherAddress = "0x2222222222222222222222222222222222222222";
const STUDIO = "https://studio.genlayer.com/api";
const V1_FACTORY = "0x4E763eE8012771846270ba88d6eBABeE29a8DD08";
const META_BRADBURY_FACTORY = oracleMeta.networks.testnetBradbury.factoryAddress;
const META_STUDIO_FACTORY = oracleMeta.networks.studionet.factoryAddress;
const META_BRADBURY_SOURCE_CHECK = oracleMeta.networks.testnetBradbury.sourceCheckAddress;
/** What the production deployment sets (Privy and OpenRouter aside). */
const PRODUCTION_ENV = { NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: V1_FACTORY, NEXT_PUBLIC_GENLAYER_RPC_URL: STUDIO };

describe("network config", () => {
  it("defaults to oracle-meta.json's defaultNetwork (Bradbury) and honours NEXT_PUBLIC_GENLAYER_NETWORK", () => {
    expect(oracleMeta.defaultNetwork).toBe("testnetBradbury");
    expect(getDefaultNetworkId({})).toBe("testnetBradbury");
    expect(getDefaultNetworkId({ NEXT_PUBLIC_GENLAYER_NETWORK: "studionet" })).toBe("studionet");
    expect(getDefaultNetworkId({ NEXT_PUBLIC_GENLAYER_NETWORK: "mainnet" })).toBe("testnetBradbury");
  });

  it("applies the legacy un-prefixed variables to the configured network, or Studio when none is set", () => {
    expect(getLegacyTargetNetworkId({})).toBe("studionet");
    expect(getLegacyTargetNetworkId({ NEXT_PUBLIC_GENLAYER_NETWORK: "testnetBradbury" })).toBe("testnetBradbury");
  });

  it("uses Studio for reads and writes on studionet", () => {
    const studio = getNetworkConfig("studionet", {});
    expect(studio.writeRpcUrl).toBe("https://studio.genlayer.com/api");
    expect(studio.readRpcUrl).toBe(studio.writeRpcUrl);
    expect(studio.proxyReads).toBe(false);
  });

  it("splits Bradbury writes (chain RPC) and reads (node RPC, proxied)", () => {
    const bradbury = getNetworkConfig("testnetBradbury", {});
    expect(bradbury.writeRpcUrl).toBe("https://rpc.testnet-chain.genlayer.com");
    expect(bradbury.readRpcUrl).toBe("https://rpc.bradbury.genlayer.com");
    expect(bradbury.proxyReads).toBe(true);
    expect(getBrowserReadEndpoint(bradbury, "https://app.example")).toBe("https://app.example/api/genlayer-rpc/testnetBradbury");
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_BRADBURY_READ_RPC_URL: "https://node.example" }).readRpcUrl).toBe("https://node.example");
  });

  it("has no Clarke read RPC unless configured", () => {
    expect(getNetworkConfig("testnetClarke", {}).readRpcUrl).toBeUndefined();
    expect(getBrowserReadEndpoint(getNetworkConfig("testnetClarke", {}))).toBeUndefined();
    expect(getNetworkConfig("testnetClarke", { NEXT_PUBLIC_CLARKE_READ_RPC_URL: "https://clarke.example" }).readRpcUrl).toBe("https://clarke.example");
  });

  it("reads per-network factories; the un-prefixed variable applies to the legacy target network", () => {
    const env = {
      NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: factoryAddress,
      NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS: otherAddress,
    };
    expect(getNetworkConfig("studionet", env)).toMatchObject({ factoryAddress, factorySource: "legacy" });
    expect(getNetworkConfig("testnetBradbury", env)).toMatchObject({ factoryAddress: otherAddress, factorySource: "env" });
    expect(getNetworkConfig("testnetClarke", env).factoryAddress).toBeUndefined();
    expect(getNetworkConfig("studionet", { NEXT_PUBLIC_IC_REGISTRY_ADDRESS: otherAddress }).factoryAddress).toBe(otherAddress);
    // With an explicit network the alias follows it.
    const bradburyAlias = getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_GENLAYER_NETWORK: "testnetBradbury", NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: factoryAddress });
    expect(bradburyAlias).toMatchObject({ factoryAddress, factorySource: "legacy", metaFactoryAddress: META_BRADBURY_FACTORY });
  });

  it("falls back to the factories and SourceCheck published in oracle-meta.json", () => {
    expect(getNetworkConfig("testnetBradbury", {})).toMatchObject({
      factoryAddress: META_BRADBURY_FACTORY,
      factorySource: "meta",
      sourceCheckAddress: META_BRADBURY_SOURCE_CHECK,
    });
    expect(getNetworkConfig("studionet", {})).toMatchObject({ factoryAddress: META_STUDIO_FACTORY, factorySource: "meta" });
    expect(getNetworkConfig("testnetClarke", {}).factoryAddress).toBeUndefined();
    // Env still wins.
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS: otherAddress }).sourceCheckAddress).toBe(otherAddress);
  });

  it("never uses the legacy alias as the Bradbury factory when the network is not set explicitly", () => {
    const bradbury = getNetworkConfig("testnetBradbury", PRODUCTION_ENV);
    expect(bradbury.factoryAddress).toBe(META_BRADBURY_FACTORY);
    expect(bradbury.factorySource).toBe("meta");
    // On Studio the v1 alias is only a candidate: it must pass the v2 check (factory-check).
    expect(getNetworkConfig("studionet", PRODUCTION_ENV)).toMatchObject({
      factoryAddress: V1_FACTORY,
      factorySource: "legacy",
      metaFactoryAddress: META_STUDIO_FACTORY,
    });
  });

  it("flags invalid factory addresses only when nothing else is usable", () => {
    const perNetwork = getNetworkConfig("studionet", { NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS: "not-an-address" });
    expect(perNetwork.factoryAddress).toBeUndefined();
    expect(perNetwork.invalidFactoryAddress).toBe(true);
    // An invalid legacy alias (a copied placeholder) gives way to the published factory.
    const legacy = getNetworkConfig("studionet", { NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: "0xXXXX" });
    expect(legacy).toMatchObject({ factoryAddress: META_STUDIO_FACTORY, invalidFactoryAddress: false });
    expect(getNetworkConfig("testnetClarke", { NEXT_PUBLIC_GENLAYER_NETWORK: "testnetClarke", NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: "0xXXXX" }).invalidFactoryAddress).toBe(true);
  });

  it("keeps the legacy write RPC override off networks it does not serve", () => {
    // Production: Studio's URL with no network set. Bradbury is the default but keeps its chain RPC.
    expect(getNetworkConfig("testnetBradbury", PRODUCTION_ENV).writeRpcUrl).toBe("https://rpc.testnet-chain.genlayer.com");
    expect(getNetworkConfig("studionet", PRODUCTION_ENV).writeRpcUrl).toBe(STUDIO);
    // Explicit Bradbury + Studio's URL: the URL belongs to another network, so it is ignored.
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_GENLAYER_NETWORK: "testnetBradbury", NEXT_PUBLIC_GENLAYER_RPC_URL: STUDIO }).writeRpcUrl)
      .toBe("https://rpc.testnet-chain.genlayer.com");
    // Explicit network + a custom node: honoured.
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_GENLAYER_NETWORK: "testnetBradbury", NEXT_PUBLIC_GENLAYER_RPC_URL: "https://my-node.example/rpc" }).writeRpcUrl)
      .toBe("https://my-node.example/rpc");
    // Studio with a custom Studio URL (self-hosted), network unset: still applies to Studio.
    const custom = getNetworkConfig("studionet", { NEXT_PUBLIC_GENLAYER_RPC_URL: "https://studio.example/api" });
    expect(custom.writeRpcUrl).toBe("https://studio.example/api");
    expect(custom.readRpcUrl).toBe("https://studio.example/api");
    // Never applied to a network that is not the legacy target.
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_GENLAYER_RPC_URL: "https://my-node.example/rpc" }).writeRpcUrl)
      .toBe("https://rpc.testnet-chain.genlayer.com");
    // Same rule for the read override.
    expect(getNetworkConfig("testnetBradbury", { NEXT_PUBLIC_GENLAYER_READ_RPC_URL: STUDIO }).readRpcUrl).toBe("https://rpc.bradbury.genlayer.com");
  });

  it("offers localnet only when it is the default or configured", () => {
    expect(getSelectableNetworks({}).map((n) => n.id)).toEqual(["studionet", "testnetBradbury", "testnetClarke"]);
    expect(getSelectableNetworks({ NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS: factoryAddress }).map((n) => n.id)).toContain("localnet");
  });

  it("reads Privy app identifiers without a development fallback", () => {
    expect(getPrivyAppId({})).toBeUndefined();
    expect(getPrivyClientId({})).toBeUndefined();
    expect(getPrivyAppId({ NEXT_PUBLIC_PRIVY_APP_ID: "privy-app" })).toBe("privy-app");
    expect(getPrivyClientId({ NEXT_PUBLIC_PRIVY_CLIENT_ID: "client-id" })).toBe("client-id");
  });
});

describe("rpc proxy method allowlist", () => {
  it("forwards reads and refuses sends", () => {
    expect(isAllowedProxyMethod("gen_call")).toBe(true);
    expect(isAllowedProxyMethod("eth_call")).toBe(true);
    expect(isAllowedProxyMethod("eth_getTransactionCount")).toBe(true);
    expect(isAllowedProxyMethod("eth_sendRawTransaction")).toBe(false);
    expect(isAllowedProxyMethod("sim_fundAccount")).toBe(false);
    expect(isAllowedProxyMethod("admin_x")).toBe(false);
    expect(isAllowedProxyMethod(42)).toBe(false);
  });
});

describe("receipt extraction", () => {
  it("extracts a deployed contract address", () => {
    expect(extractOracleAddressFromReceipt({ txDataDecoded: { type: "deploy", contractAddress: factoryAddress } } as never)).toBe(factoryAddress);
    expect(extractOracleAddressFromReceipt({ data: { contract_address: otherAddress } } as never)).toBe(otherAddress);
  });

  it("extracts a returned address from the leader receipt", () => {
    expect(extractReturnedAddress({ consensus_data: { leader_receipt: [{ result: { payload: { readable: `"${factoryAddress}"` }, readable: `"${factoryAddress}"` } }] } })).toBe(factoryAddress);
    expect(extractReturnedAddress({ consensus_data: { leader_receipt: [{ result: `"${otherAddress}"` }] } })).toBe(otherAddress);
    expect(extractReturnedAddress({ consensus_data: { leader_receipt: [{ result: { status: "return", payload: { readable: `"${factoryAddress}"` } } }] } })).toBe(factoryAddress);
    expect(extractReturnedAddress({})).toBeNull();
  });
});

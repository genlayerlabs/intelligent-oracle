import { describe, expect, it } from "vitest";
import {
  extractOracleAddressFromReceipt,
  extractReturnedAddress,
  getBrowserReadEndpoint,
  getDefaultNetworkId,
  getNetworkConfig,
  getPrivyAppId,
  getPrivyClientId,
  getSelectableNetworks,
} from "@/lib/genlayer-config";
import { isAllowedProxyMethod } from "@/lib/rpc-proxy";

const factoryAddress = "0x1111111111111111111111111111111111111111";
const otherAddress = "0x2222222222222222222222222222222222222222";

describe("network config", () => {
  it("defaults to hosted Studio and honours NEXT_PUBLIC_GENLAYER_NETWORK", () => {
    expect(getDefaultNetworkId({})).toBe("studionet");
    expect(getDefaultNetworkId({ NEXT_PUBLIC_GENLAYER_NETWORK: "testnetBradbury" })).toBe("testnetBradbury");
    expect(getDefaultNetworkId({ NEXT_PUBLIC_GENLAYER_NETWORK: "mainnet" })).toBe("studionet");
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

  it("reads per-network factories; the un-prefixed variable applies to the default network", () => {
    const env = {
      NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: factoryAddress,
      NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS: otherAddress,
    };
    expect(getNetworkConfig("studionet", env).factoryAddress).toBe(factoryAddress);
    expect(getNetworkConfig("testnetBradbury", env).factoryAddress).toBe(otherAddress);
    expect(getNetworkConfig("testnetClarke", env).factoryAddress).toBeUndefined();
    expect(getNetworkConfig("studionet", { NEXT_PUBLIC_IC_REGISTRY_ADDRESS: otherAddress }).factoryAddress).toBe(otherAddress);
  });

  it("flags invalid factory addresses", () => {
    const config = getNetworkConfig("studionet", { NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: "not-an-address" });
    expect(config.factoryAddress).toBeUndefined();
    expect(config.invalidFactoryAddress).toBe(true);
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

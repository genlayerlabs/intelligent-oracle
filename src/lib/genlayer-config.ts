import { localnet, studionet, testnetBradbury, testnetClarke } from "genlayer-js/chains";
import type { Address, GenLayerChain, GenLayerTransaction } from "genlayer-js/types";
import { isAddress } from "viem";
import oracleMeta from "../../public/oracle-meta.json";

// ---------------------------------------------------------------------------
// Networks
//
// The app talks to one GenLayer network at a time and lets the user switch (W5). Every
// network has two endpoints:
//   - writeRpcUrl: the chain RPC the wallet signs against (eth_sendTransaction).
//   - readRpcUrl:  a GenLayer node RPC that serves gen_call (readContract, fee estimates).
// On Studio both are the same URL. On Bradbury the chain RPC serves no gen_call, so reads go
// to the public node RPC. Clarke has no published node RPC yet: reads need an env override.
// Node RPCs do not answer CORS preflights, so the browser reaches them through the
// same-origin proxy `/api/genlayer-rpc/<network>` (see src/app/api/genlayer-rpc).
// ---------------------------------------------------------------------------

export const NETWORK_IDS = ["studionet", "testnetBradbury", "testnetClarke", "localnet"] as const;
export type NetworkId = (typeof NETWORK_IDS)[number];

const CHAINS: Record<NetworkId, GenLayerChain> = {
  studionet,
  localnet,
  testnetBradbury,
  testnetClarke,
};

const LABELS: Record<NetworkId, string> = {
  studionet: "Studio",
  localnet: "Localnet",
  testnetBradbury: "Bradbury",
  testnetClarke: "Clarke",
};

const DEFAULT_READ_RPC: Partial<Record<NetworkId, string>> = {
  testnetBradbury: "https://rpc.bradbury.genlayer.com",
};

// ---------------------------------------------------------------------------
// Published pointers (public/oracle-meta.json, bundled at build time)
//
// The same file agents fetch from the site. It is the fallback for every per-network
// factory and SourceCheck address, and it names the default network, so a deployment with
// no GenLayer env at all still works. Env vars win when they are set (and valid).
// ---------------------------------------------------------------------------

interface MetaNetwork {
  rpcUrl?: string | null;
  readRpcUrl?: string | null;
  factoryAddress?: string | null;
  sourceCheckAddress?: string | null;
}

interface OracleMeta {
  defaultNetwork?: string;
  networks?: Partial<Record<string, MetaNetwork>>;
}

/** Used when neither the env nor oracle-meta.json names a valid default network. */
export const FALLBACK_DEFAULT_NETWORK: NetworkId = "testnetBradbury";

/**
 * The network the legacy single-network variables (`NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS`,
 * `NEXT_PUBLIC_IC_REGISTRY_ADDRESS`, `NEXT_PUBLIC_GENLAYER_RPC_URL`,
 * `NEXT_PUBLIC_GENLAYER_READ_RPC_URL`) were written for when `NEXT_PUBLIC_GENLAYER_NETWORK`
 * is unset: Studio, the default before 2.0.1.
 */
export const LEGACY_DEFAULT_NETWORK: NetworkId = "studionet";

function metaAddress(value: string | null | undefined): Address | undefined {
  const trimmed = value?.trim();
  return trimmed && isAddress(trimmed) ? (trimmed as Address) : undefined;
}

export function getMetaNetwork(id: NetworkId, meta: OracleMeta = oracleMeta as OracleMeta): MetaNetwork {
  return meta.networks?.[id] ?? {};
}

export function getMetaDefaultNetworkId(meta: OracleMeta = oracleMeta as OracleMeta): NetworkId {
  return isNetworkId(meta.defaultNetwork) ? meta.defaultNetwork : FALLBACK_DEFAULT_NETWORK;
}

function hostOf(url: string | null | undefined): string | undefined {
  if (!url) return undefined;
  try {
    return new URL(url).host.toLowerCase();
  } catch {
    return undefined;
  }
}

/** RPC hosts that are known to serve a given network (chain definitions + oracle-meta.json). */
function knownRpcHosts(id: NetworkId): Set<string> {
  const chain = CHAINS[id];
  const meta = getMetaNetwork(id);
  return new Set(
    [...chain.rpcUrls.default.http, DEFAULT_READ_RPC[id], meta.rpcUrl, meta.readRpcUrl]
      .map(hostOf)
      .filter((host): host is string => Boolean(host)),
  );
}

/**
 * Whether an RPC URL can serve `id`: unknown hosts (a custom node) are accepted; a host that
 * is known to serve only other networks (Studio's URL for Bradbury, say) is not.
 */
export function rpcUrlPlausiblyServes(id: NetworkId, url: string): boolean {
  const host = hostOf(url);
  if (!host) return false;
  if (knownRpcHosts(id).has(host)) return true;
  return !NETWORK_IDS.some((other) => other !== id && knownRpcHosts(other).has(host));
}

const warned = new Set<string>();

/** Config warnings, once per message (the config is rebuilt on every render). */
function warn(message: string) {
  if (warned.has(message)) return;
  warned.add(message);
  console.warn(`[intelligent-oracle] ${message}`);
}

export type FactorySource = "env" | "legacy" | "meta";

export interface NetworkConfig {
  id: NetworkId;
  label: string;
  chain: GenLayerChain;
  chainId: number;
  isStudio: boolean;
  /** Chain RPC: wallet transactions. */
  writeRpcUrl: string;
  /** GenLayer node RPC: gen_call reads and fee estimates. Undefined when none is known. */
  readRpcUrl?: string;
  /** Route browser reads through the same-origin proxy (node RPCs send no CORS headers). */
  proxyReads: boolean;
  /**
   * The factory to use. When `factorySource` is "legacy" it still has to pass the v2 check
   * (see src/lib/factory-check.ts) before the app uses it; `metaFactoryAddress` replaces it
   * when it fails.
   */
  factoryAddress?: Address;
  /** Where `factoryAddress` came from: a per-network env var, the legacy alias, or oracle-meta.json. */
  factorySource?: FactorySource;
  /** The factory published in oracle-meta.json for this network. */
  metaFactoryAddress?: Address;
  /** Set when a configured factory value is present but not an address and nothing else is usable. */
  invalidFactoryAddress: boolean;
  sourceCheckAddress?: Address;
  explorerUrl?: string;
}

/**
 * Public env, read with literal `process.env.NEXT_PUBLIC_*` references so Next.js inlines
 * them into the client bundle. Tests pass an explicit object instead.
 */
export type PublicGenLayerEnv = Partial<Record<
  | "NEXT_PUBLIC_GENLAYER_NETWORK"
  | "NEXT_PUBLIC_GENLAYER_RPC_URL"
  | "NEXT_PUBLIC_GENLAYER_READ_RPC_URL"
  | "NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS"
  | "NEXT_PUBLIC_IC_REGISTRY_ADDRESS"
  | "NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS"
  | "NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS"
  | "NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS"
  | "NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS"
  | "NEXT_PUBLIC_LOCALNET_RPC_URL"
  | "NEXT_PUBLIC_BRADBURY_READ_RPC_URL"
  | "NEXT_PUBLIC_CLARKE_READ_RPC_URL"
  | "NEXT_PUBLIC_STUDIONET_SOURCE_CHECK_ADDRESS"
  | "NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS"
  | "NEXT_PUBLIC_CLARKE_SOURCE_CHECK_ADDRESS"
  | "NEXT_PUBLIC_LOCALNET_SOURCE_CHECK_ADDRESS"
  | "NEXT_PUBLIC_PRIVY_APP_ID"
  | "NEXT_PUBLIC_PRIVY_CLIENT_ID",
  string
>>;

function processEnv(): PublicGenLayerEnv {
  return {
    NEXT_PUBLIC_GENLAYER_NETWORK: process.env.NEXT_PUBLIC_GENLAYER_NETWORK,
    NEXT_PUBLIC_GENLAYER_RPC_URL: process.env.NEXT_PUBLIC_GENLAYER_RPC_URL,
    NEXT_PUBLIC_GENLAYER_READ_RPC_URL: process.env.NEXT_PUBLIC_GENLAYER_READ_RPC_URL,
    NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS: process.env.NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS,
    NEXT_PUBLIC_IC_REGISTRY_ADDRESS: process.env.NEXT_PUBLIC_IC_REGISTRY_ADDRESS,
    NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS: process.env.NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS,
    NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS: process.env.NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS,
    NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS: process.env.NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS,
    NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS: process.env.NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS,
    NEXT_PUBLIC_LOCALNET_RPC_URL: process.env.NEXT_PUBLIC_LOCALNET_RPC_URL,
    NEXT_PUBLIC_BRADBURY_READ_RPC_URL: process.env.NEXT_PUBLIC_BRADBURY_READ_RPC_URL,
    NEXT_PUBLIC_CLARKE_READ_RPC_URL: process.env.NEXT_PUBLIC_CLARKE_READ_RPC_URL,
    NEXT_PUBLIC_STUDIONET_SOURCE_CHECK_ADDRESS: process.env.NEXT_PUBLIC_STUDIONET_SOURCE_CHECK_ADDRESS,
    NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS: process.env.NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS,
    NEXT_PUBLIC_CLARKE_SOURCE_CHECK_ADDRESS: process.env.NEXT_PUBLIC_CLARKE_SOURCE_CHECK_ADDRESS,
    NEXT_PUBLIC_LOCALNET_SOURCE_CHECK_ADDRESS: process.env.NEXT_PUBLIC_LOCALNET_SOURCE_CHECK_ADDRESS,
    NEXT_PUBLIC_PRIVY_APP_ID: process.env.NEXT_PUBLIC_PRIVY_APP_ID,
    NEXT_PUBLIC_PRIVY_CLIENT_ID: process.env.NEXT_PUBLIC_PRIVY_CLIENT_ID,
  };
}

function trim(value: string | undefined): string | undefined {
  const trimmed = value?.trim();
  return trimmed || undefined;
}

export function isNetworkId(value: unknown): value is NetworkId {
  return typeof value === "string" && (NETWORK_IDS as readonly string[]).includes(value);
}

/** `NEXT_PUBLIC_GENLAYER_NETWORK` when it names a network, else undefined. */
export function getConfiguredNetworkId(env: PublicGenLayerEnv = processEnv()): NetworkId | undefined {
  const configured = trim(env.NEXT_PUBLIC_GENLAYER_NETWORK);
  return isNetworkId(configured) ? configured : undefined;
}

/** `NEXT_PUBLIC_GENLAYER_NETWORK`, else oracle-meta.json's `defaultNetwork` (Bradbury). */
export function getDefaultNetworkId(env: PublicGenLayerEnv = processEnv()): NetworkId {
  return getConfiguredNetworkId(env) ?? getMetaDefaultNetworkId();
}

/**
 * The network the legacy un-prefixed variables apply to: the explicitly configured network,
 * or Studio when `NEXT_PUBLIC_GENLAYER_NETWORK` is unset (they predate the network switch,
 * when Studio was the only default). They never follow the meta default to another chain.
 */
export function getLegacyTargetNetworkId(env: PublicGenLayerEnv = processEnv()): NetworkId {
  return getConfiguredNetworkId(env) ?? LEGACY_DEFAULT_NETWORK;
}

function perNetworkFactoryValue(id: NetworkId, env: PublicGenLayerEnv): string | undefined {
  return trim({
    studionet: env.NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS,
    localnet: env.NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS,
    testnetBradbury: env.NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS,
    testnetClarke: env.NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS,
  }[id]);
}

function resolveFactory(id: NetworkId, env: PublicGenLayerEnv): Pick<NetworkConfig, "factoryAddress" | "factorySource" | "metaFactoryAddress" | "invalidFactoryAddress"> {
  const metaFactoryAddress = metaAddress(getMetaNetwork(id).factoryAddress);
  const perNetwork = perNetworkFactoryValue(id, env);
  if (perNetwork) {
    // An explicit per-network value is the operator's choice: an invalid one is an error.
    if (isAddress(perNetwork)) return { factoryAddress: perNetwork as Address, factorySource: "env", metaFactoryAddress, invalidFactoryAddress: false };
    return { metaFactoryAddress, invalidFactoryAddress: true };
  }
  const legacy = id === getLegacyTargetNetworkId(env)
    ? trim(env.NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS) || trim(env.NEXT_PUBLIC_IC_REGISTRY_ADDRESS)
    : undefined;
  if (legacy && isAddress(legacy)) {
    return { factoryAddress: legacy as Address, factorySource: "legacy", metaFactoryAddress, invalidFactoryAddress: false };
  }
  if (legacy) warn(`Ignoring NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS for ${id}: "${legacy}" is not an address.`);
  if (metaFactoryAddress) return { factoryAddress: metaFactoryAddress, factorySource: "meta", metaFactoryAddress, invalidFactoryAddress: false };
  return { invalidFactoryAddress: Boolean(legacy) };
}

function sourceCheckAddressFor(id: NetworkId, env: PublicGenLayerEnv): Address | undefined {
  const value = trim({
    studionet: env.NEXT_PUBLIC_STUDIONET_SOURCE_CHECK_ADDRESS,
    localnet: env.NEXT_PUBLIC_LOCALNET_SOURCE_CHECK_ADDRESS,
    testnetBradbury: env.NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS,
    testnetClarke: env.NEXT_PUBLIC_CLARKE_SOURCE_CHECK_ADDRESS,
  }[id]);
  if (value && isAddress(value)) return value as Address;
  return metaAddress(getMetaNetwork(id).sourceCheckAddress);
}

/**
 * The legacy write-RPC override for `id`, when it applies: only on the legacy target network
 * (see getLegacyTargetNetworkId) and only when the URL is not a known RPC of another network.
 */
function legacyRpcOverride(id: NetworkId, env: PublicGenLayerEnv, key: "NEXT_PUBLIC_GENLAYER_RPC_URL" | "NEXT_PUBLIC_GENLAYER_READ_RPC_URL"): string | undefined {
  const url = trim(env[key]);
  if (!url || id !== getLegacyTargetNetworkId(env)) return undefined;
  if (!rpcUrlPlausiblyServes(id, url)) {
    warn(`Ignoring ${key} for ${id}: ${url} serves another network.`);
    return undefined;
  }
  return url;
}

export function getNetworkConfig(id: NetworkId, env: PublicGenLayerEnv = processEnv()): NetworkConfig {
  const chain = CHAINS[id];
  const chainRpc = chain.rpcUrls.default.http[0];

  let writeRpcUrl = chainRpc;
  if (id === "localnet") writeRpcUrl = trim(env.NEXT_PUBLIC_LOCALNET_RPC_URL) ?? chainRpc;
  // Legacy single-network override (see legacyRpcOverride for when it applies).
  writeRpcUrl = legacyRpcOverride(id, env, "NEXT_PUBLIC_GENLAYER_RPC_URL") ?? writeRpcUrl;

  let readRpcUrl: string | undefined;
  if (chain.isStudio) readRpcUrl = writeRpcUrl;
  else {
    const perNetwork = id === "testnetBradbury"
      ? trim(env.NEXT_PUBLIC_BRADBURY_READ_RPC_URL)
      : trim(env.NEXT_PUBLIC_CLARKE_READ_RPC_URL);
    readRpcUrl = perNetwork ?? legacyRpcOverride(id, env, "NEXT_PUBLIC_GENLAYER_READ_RPC_URL") ?? DEFAULT_READ_RPC[id] ?? getMetaNetwork(id).readRpcUrl ?? undefined;
  }

  return {
    id,
    label: LABELS[id],
    chain,
    chainId: chain.id,
    isStudio: Boolean(chain.isStudio),
    writeRpcUrl,
    readRpcUrl,
    proxyReads: !chain.isStudio,
    ...resolveFactory(id, env),
    sourceCheckAddress: sourceCheckAddressFor(id, env),
    explorerUrl: chain.blockExplorers?.default.url,
  };
}

export function getAllNetworkConfigs(env: PublicGenLayerEnv = processEnv()): NetworkConfig[] {
  return NETWORK_IDS.map((id) => getNetworkConfig(id, env));
}

/**
 * Networks offered in the switcher: hosted Studio, Bradbury and Clarke always; localnet only
 * when it is the default or has a factory configured (it needs a local Studio).
 */
export function getSelectableNetworks(env: PublicGenLayerEnv = processEnv()): NetworkConfig[] {
  const defaultId = getDefaultNetworkId(env);
  return getAllNetworkConfigs(env).filter(
    (network) => network.id !== "localnet" || network.id === defaultId || Boolean(network.factoryAddress),
  );
}

/**
 * The endpoint a browser-side read client should use. Proxied networks go through the
 * same-origin route; Studio is called directly.
 */
export function getBrowserReadEndpoint(network: NetworkConfig, origin?: string): string | undefined {
  if (!network.readRpcUrl) return undefined;
  if (!network.proxyReads) return network.readRpcUrl;
  const path = `/api/genlayer-rpc/${network.id}`;
  return origin ? `${origin}${path}` : path;
}

/** Wallet-facing chain definition (viem `Chain`) for a network, with its write RPC. */
export function walletChainFor(network: NetworkConfig): GenLayerChain {
  return {
    ...network.chain,
    rpcUrls: {
      ...network.chain.rpcUrls,
      default: { http: [network.writeRpcUrl] },
    },
  } as GenLayerChain;
}

export function getPrivyAppId(env: PublicGenLayerEnv = processEnv()) {
  return trim(env.NEXT_PUBLIC_PRIVY_APP_ID);
}

export function getPrivyClientId(env: PublicGenLayerEnv = processEnv()) {
  return trim(env.NEXT_PUBLIC_PRIVY_CLIENT_ID);
}

// ---------------------------------------------------------------------------
// Receipt helpers
// ---------------------------------------------------------------------------

function addressFromValue(value: unknown): Address | null {
  return typeof value === "string" && isAddress(value) ? (value as Address) : null;
}

export function extractOracleAddressFromReceipt(receipt: Partial<GenLayerTransaction> | null | undefined): Address | null {
  if (!receipt) return null;

  const decoded = receipt.txDataDecoded as Record<string, unknown> | undefined;
  if (decoded && "contractAddress" in decoded) {
    const decodedAddress = addressFromValue(decoded.contractAddress);
    if (decodedAddress) return decodedAddress;
  }

  const data = receipt.data as Record<string, unknown> | undefined;
  const dataAddress = addressFromValue(data?.contract_address);
  if (dataAddress) return dataAddress;

  return addressFromValue(data?.contractAddress);
}

/**
 * The value a write returned, from a decided receipt. `create_oracle` returns the new oracle
 * address. Receipts differ between Studio and testnets, so look in the known places.
 */
export function extractReturnedAddress(receipt: unknown): Address | null {
  if (!receipt || typeof receipt !== "object") return null;
  const record = receipt as Record<string, unknown>;
  const consensus = record.consensus_data as Record<string, unknown> | undefined;
  const leader = Array.isArray(consensus?.leader_receipt) ? consensus?.leader_receipt[0] : consensus?.leader_receipt;
  // Studio: leader_receipt[0].result = {status: "return", payload: {readable: "\"0x…\""}}.
  const roots: unknown[] = [(leader as Record<string, unknown> | undefined)?.result, record.result, record.returnValue];
  const search = (value: unknown, depth: number): Address | null => {
    if (typeof value === "string") {
      const match = /0x[0-9a-fA-F]{40}(?![0-9a-fA-F])/.exec(value);
      return match && isAddress(match[0]) ? (match[0] as Address) : null;
    }
    if (depth <= 0 || !value || typeof value !== "object") return null;
    const object = value as Record<string, unknown>;
    for (const key of ["readable", "payload", "value", "result"]) {
      const found = search(object[key], depth - 1);
      if (found) return found;
    }
    return null;
  };
  for (const root of roots) {
    const found = search(root, 3);
    if (found) return found;
  }
  return null;
}

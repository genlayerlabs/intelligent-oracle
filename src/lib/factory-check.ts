import type { Address } from "genlayer-js/types";
import type { NetworkConfig } from "@/lib/genlayer-config";
import { isTransientRpcError, withRetry } from "@/lib/rpc-throttle";

// The legacy NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS predates v2, and deployments still point it
// at the v1 factory. Before the app uses an address that came from it, it checks the
// contract answers `get_oracle_count`, a view only the v2 factory has. A v1 factory (or no
// contract at all) fails it; the app then falls back to the factory in oracle-meta.json and
// warns in the console. Per-network env vars and oracle-meta.json are trusted unchecked.

/** true: v2 factory. false: answered, but not a v2 factory. null: no answer (RPC busy or down). */
export type FactoryVerdict = boolean | null;

export type FactoryProbe = (address: Address) => Promise<unknown>;

const verdicts = new Map<string, Promise<FactoryVerdict>>();
const STORAGE_PREFIX = "io.factory-v2";

function cacheKey(network: Pick<NetworkConfig, "id">, address: Address) {
  return `${STORAGE_PREFIX}.${network.id}.${address.toLowerCase()}`;
}

function readStored(key: string): FactoryVerdict {
  if (typeof window === "undefined") return null;
  const value = window.sessionStorage.getItem(key);
  return value === "1" ? true : value === "0" ? false : null;
}

function store(key: string, verdict: boolean) {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(key, verdict ? "1" : "0");
  } catch {
    // Storage full or blocked: the in-memory cache still holds it.
  }
}

/** Whether `address` is a v2 factory. Definite answers are cached for the session. */
export function checkV2Factory(network: Pick<NetworkConfig, "id">, address: Address, probe: FactoryProbe): Promise<FactoryVerdict> {
  const key = cacheKey(network, address);
  const stored = readStored(key);
  if (stored !== null) return Promise.resolve(stored);
  const pending = verdicts.get(key);
  if (pending) return pending;
  const run = withRetry(() => probe(address), { retries: 3, isRetryable: isTransientRpcError })
    .then(() => true as FactoryVerdict)
    .catch((error: unknown) => (isTransientRpcError(error) ? null : false))
    .then((verdict) => {
      if (verdict === null) verdicts.delete(key);
      else store(key, verdict);
      return verdict;
    });
  verdicts.set(key, run);
  return run;
}

/** True when the network's configured factory must pass the v2 check before use. */
export function needsFactoryCheck(network: Pick<NetworkConfig, "factorySource" | "factoryAddress" | "metaFactoryAddress">): boolean {
  if (network.factorySource !== "legacy" || !network.factoryAddress) return false;
  return network.factoryAddress.toLowerCase() !== network.metaFactoryAddress?.toLowerCase();
}

export interface EffectiveFactory {
  address?: Address;
  /** The legacy address that failed the v2 check, when it was replaced or dropped. */
  rejected?: Address;
}

/**
 * The factory the app should use on `network`. A legacy-alias address is kept only if it is
 * a v2 factory; otherwise oracle-meta.json's address replaces it. When the check gets no
 * answer, the published address is used for now and the check runs again next time.
 */
export async function resolveEffectiveFactory(
  network: Pick<NetworkConfig, "id" | "label" | "factorySource" | "factoryAddress" | "metaFactoryAddress">,
  probe: FactoryProbe,
): Promise<EffectiveFactory> {
  if (!needsFactoryCheck(network)) return { address: network.factoryAddress };
  const candidate = network.factoryAddress!;
  const verdict = await checkV2Factory(network, candidate, probe);
  if (verdict === true) return { address: candidate };
  if (verdict === false) {
    console.warn(
      `[intelligent-oracle] NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS ${candidate} is not an Intelligent Oracle v2 factory on ${network.label} (no get_oracle_count). `
      + (network.metaFactoryAddress ? `Using the published factory ${network.metaFactoryAddress} instead.` : "No published factory to fall back to."),
    );
    return { address: network.metaFactoryAddress, rejected: candidate };
  }
  return { address: network.metaFactoryAddress ?? candidate };
}

/** Test hook: forget cached verdicts. */
export function resetFactoryChecks() {
  verdicts.clear();
}

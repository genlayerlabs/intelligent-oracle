"use client";

import { createClient } from "genlayer-js";
import type { Address, CalldataEncodable, TransactionHash } from "genlayer-js/types";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useAccount, useChainId } from "wagmi";
import {
  extractReturnedAddress,
  getBrowserReadEndpoint,
  type NetworkConfig,
} from "@/lib/genlayer-config";
import { needsFactoryCheck, resolveEffectiveFactory, type EffectiveFactory } from "@/lib/factory-check";
import { useNetwork } from "@/lib/network-context";
import {
  formatValidationError,
  oracleConfigToCreateParams,
  parseOracleConfig,
} from "@/lib/oracle-config";
import {
  newAttemptKey,
  normalizeAttempt,
  normalizeOracle,
  parseRevert,
  type Oracle,
  type OracleAttempt,
} from "@/lib/oracle-state";
import { isRateLimitError, isTransientRpcError, mapSettledWithLimit, withRetry } from "@/lib/rpc-throttle";
import type { CreateOracleResult, OracleConfig } from "@/lib/types";
import {
  addOrUpdateWalletChain,
  assertPublicRpcConfiguration,
  assertWalletRpcReachable,
  ensureWalletChain,
  normalizeWalletError,
  type WalletRpcProvider,
} from "@/lib/wallet-rpc";
import { estimateWriteFees, failedExecution, waitForDecision } from "@/lib/write-fees";

type GenLayerClient = ReturnType<typeof createClient>;
type GenLayerClientConfig = NonNullable<Parameters<typeof createClient>[0]>;
type GenLayerProvider = GenLayerClientConfig["provider"];
type WriteCall = { address: Address; functionName: string; args: CalldataEncodable[]; value: bigint };

const RECEIPT_INTERVAL_MS = 3000;
const RECEIPT_RETRIES = 200; // ~10 minutes: testnet consensus is slower than Studio
const DEPLOY_POLL_MS = 10_000;
/** Parallel reads per refresh: Studio allows about 30 requests a minute per client. */
const READ_CONCURRENCY = 4;

function storageKey(network: NetworkConfig, factoryAddress: Address | undefined) {
  return `io-explorer.oracles.${network.id}.${factoryAddress ?? "none"}`;
}

function loadCachedOracles(key: string): Oracle[] {
  if (typeof window === "undefined") return [];
  try {
    const cached = window.localStorage.getItem(key);
    return cached ? (JSON.parse(cached) as Oracle[]) : [];
  } catch {
    window.localStorage.removeItem(key);
    return [];
  }
}

function saveCachedOracles(key: string, oracles: Oracle[]) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(key, JSON.stringify(oracles));
  } catch {
    // Quota exceeded: the list still shows; it is just not cached.
  }
}

/** A final oracle (Resolved / Void) never changes again: no need to read it on every refresh. */
function isSettled(oracle: Oracle | undefined): oracle is Oracle {
  return Boolean(oracle && !oracle.deploying && (oracle.status === "Resolved" || oracle.status === "Void"));
}

function errorText(error: unknown) {
  return error instanceof Error ? error.message : String(error || "");
}

function normalizeReadError(network: NetworkConfig, error: unknown, fallback: string) {
  const message = errorText(error);
  if (isRateLimitError(error)) {
    return `The ${network.label} RPC is busy or rate limiting. Wait a moment, then refresh.`;
  }
  if (/failed to fetch|network|fetch failed|unreachable/i.test(message)) {
    return `Unable to reach the ${network.label} RPC. Check the RPC URL or try again in a moment.`;
  }
  return message || fallback;
}

/** Decodes the revert text from a failed fee estimate (`cause.data.receipt.result`, base64). */
export function simulatedRevert(error: unknown): string | null {
  let current: unknown = error;
  for (let depth = 0; depth < 4 && current && typeof current === "object"; depth += 1) {
    const record = current as { data?: { receipt?: { execution_result?: string; result?: unknown } }; cause?: unknown };
    const receipt = record.data?.receipt;
    if (receipt?.execution_result === "ERROR" && typeof receipt.result === "string") {
      try {
        const text = atob(receipt.result).replace(/^[\x00-\x1f]+/, "").trim();
        return text || null;
      } catch {
        return null;
      }
    }
    current = record.cause;
  }
  return null;
}

/**
 * Networks with a fee policy (testnets, and hosted Studio too) reject transactions without
 * `fees`; `create_oracle` must also fund the child deploy message (see estimateWriteFees).
 * Where no estimator exists (policy off, older Studio), send none.
 */
async function feesFor(client: GenLayerClient, network: NetworkConfig, call: WriteCall) {
  try {
    // The client's account (the wallet address) is the simulated sender.
    return await estimateWriteFees(client, call, { deploysChild: call.functionName === "create_oracle" });
  } catch (error) {
    // The estimator executes the call: a contract revert comes back as "execution failed"
    // with the leader receipt attached. Surface the tagged revert instead of a fee error.
    const revert = simulatedRevert(error);
    if (revert) throw new Error(revert);
    // Testnet nodes report a simulated revert without its message, followed by the whole
    // GenVM log. Say what happened instead of dumping the log.
    if (/execution failed: user error/i.test(errorText(error))) {
      throw new Error(`The call reverts when ${network.label} simulates it (the node gives no reason). Nothing was sent. Check the oracle's status, dates and policy.`);
    }
    throw new Error(`Unable to estimate fees on ${network.label}: ${errorText(error)}`);
  }
}

export function useGenLayer() {
  const { network, resolved: networkResolved } = useNetwork();
  const invalidFactoryAddress = network.invalidFactoryAddress;
  const readEndpoint = useMemo(
    () => getBrowserReadEndpoint(network, typeof window === "undefined" ? undefined : window.location.origin),
    [network],
  );
  const { address: walletAddress, connector, isConnected } = useAccount();
  const chainId = useChainId();
  const walletConnected = Boolean(isConnected && walletAddress && connector);
  const wrongNetwork = walletConnected && chainId !== network.chainId;
  const [oracles, setOracles] = useState<Oracle[]>([]);
  const [loading, setLoading] = useState(false);
  const [lastError, setLastError] = useState("");

  const readClient = useMemo(
    () => (readEndpoint ? createClient({ chain: network.chain, endpoint: readEndpoint }) : null),
    [network, readEndpoint],
  );

  // A factory from the legacy un-prefixed env var must prove it is v2 first (factory-check).
  const factoryCheckKey = needsFactoryCheck(network) ? `${network.id}:${network.factoryAddress}` : "";
  const [checkedFactory, setCheckedFactory] = useState<{ key: string; result: EffectiveFactory } | null>(null);
  useEffect(() => {
    if (!factoryCheckKey || !readClient || !networkResolved) return;
    let cancelled = false;
    void resolveEffectiveFactory(network, (address) => readClient.readContract({ address, functionName: "get_oracle_count", args: [] }))
      .then((result) => {
        if (!cancelled) setCheckedFactory({ key: factoryCheckKey, result });
      });
    return () => {
      cancelled = true;
    };
  }, [factoryCheckKey, network, networkResolved, readClient]);
  const factoryCheck = factoryCheckKey
    ? (checkedFactory?.key === factoryCheckKey ? checkedFactory.result : null)
    : { address: network.factoryAddress };
  const factoryChecking = Boolean(factoryCheckKey && !factoryCheck && readClient);
  const factoryAddress = factoryCheck?.address ?? (factoryCheckKey && !readClient ? network.metaFactoryAddress : undefined);

  /** Reads of a known oracle need only a read endpoint (and the final network choice). */
  const readReady = networkResolved && Boolean(readEndpoint);
  /** Listing and creating also need the factory. */
  const ready = readReady && Boolean(factoryAddress);

  const readConfigError = !readEndpoint ? `No GenLayer node RPC is configured for ${network.label} reads.` : "";
  const configError = readConfigError
    || (invalidFactoryAddress
      ? "Factory address is invalid."
      : !factoryAddress && !factoryChecking && networkResolved
        ? factoryCheck?.rejected
          ? `The configured factory ${factoryCheck.rejected} is not an Intelligent Oracle v2 factory, and none is published for ${network.label}.`
          : `No Intelligent Oracle v2 factory is configured for ${network.label}.`
        : "");

  const cacheKey = storageKey(network, factoryAddress);
  // The network/factory the latest render targets: late answers for another one are dropped.
  const activeKey = useRef(cacheKey);
  useEffect(() => {
    activeKey.current = cacheKey;
    setOracles(loadCachedOracles(cacheKey));
    setLastError("");
  }, [cacheKey]);

  const requireReadClient = useCallback(() => {
    if (!readClient) throw new Error(configError || "Reads are not configured.");
    return readClient;
  }, [configError, readClient]);

  const getWalletProvider = useCallback(async () => {
    if (!walletAddress || !connector) throw new Error("Connect your wallet to continue.");
    const provider = await connector.getProvider().catch(() => null);
    if (!provider) throw new Error("Reconnect your wallet and try again.");
    return provider as GenLayerProvider & WalletRpcProvider;
  }, [connector, walletAddress]);

  const walletTarget = useMemo(() => ({
    chainId: network.chainId,
    chainName: network.isStudio ? "GenLayer Studio Network" : "GenLayer Chain Testnet",
    nativeCurrency: network.chain.nativeCurrency,
    rpcUrl: network.writeRpcUrl,
  }), [network]);

  const setupNetwork = useCallback(async () => {
    const origin = typeof window === "undefined" ? undefined : window.location.origin;
    assertPublicRpcConfiguration(network.writeRpcUrl, origin);
    const walletProvider = await getWalletProvider();
    try {
      await ensureWalletChain(walletProvider, walletTarget);
      await assertWalletRpcReachable(walletProvider, network.writeRpcUrl, origin);
    } catch (error) {
      if (error instanceof Error && /cannot reach|failed to fetch|rpc/i.test(error.message)) {
        await addOrUpdateWalletChain(walletProvider, walletTarget);
        await assertWalletRpcReachable(walletProvider, network.writeRpcUrl, origin);
        return;
      }
      throw new Error(normalizeWalletError(error, `Unable to add or switch to ${network.label}.`));
    }
  }, [getWalletProvider, network, walletTarget]);

  const getWriteClient = useCallback(async () => {
    const origin = typeof window === "undefined" ? undefined : window.location.origin;
    assertPublicRpcConfiguration(network.writeRpcUrl, origin);
    const walletProvider = await getWalletProvider();
    try {
      await ensureWalletChain(walletProvider, walletTarget);
      await assertWalletRpcReachable(walletProvider, network.writeRpcUrl, origin);
    } catch (error) {
      throw new Error(normalizeWalletError(error, `Switch your wallet to ${network.label} and try again.`));
    }
    // The wallet signs and sends; everything else (nonce, fee policy, gen_call estimates)
    // goes to the read endpoint, which is a GenLayer node RPC on testnets.
    return createClient({
      chain: network.chain,
      account: walletAddress as Address,
      provider: walletProvider,
      endpoint: readEndpoint ?? network.writeRpcUrl,
    });
  }, [getWalletProvider, network, readEndpoint, walletAddress, walletTarget]);

  /** Send a write with fees (where required) and wait until consensus decides it. */
  const sendWrite = useCallback(async (call: WriteCall, fallbackMessage: string) => {
    let hash: TransactionHash;
    let writeClient: GenLayerClient;
    try {
      writeClient = await getWriteClient();
      const fees = await feesFor(writeClient, network, call);
      hash = (await writeClient.writeContract({ ...call, ...fees })) as TransactionHash;
    } catch (error) {
      const revert = parseRevert(error);
      if (revert.tag) throw new Error(revert.message);
      throw new Error(normalizeWalletError(error, `${fallbackMessage} ${errorText(error)}`.trim()));
    }
    const receipt = await waitForDecision(requireReadClient(), hash, {
      interval: RECEIPT_INTERVAL_MS,
      retries: RECEIPT_RETRIES,
    });
    const failure = failedExecution(receipt);
    if (failure) {
      const revert = parseRevert(failure);
      throw new Error(revert.tag ? revert.message : `The transaction failed: ${failure.slice(0, 300)}`);
    }
    return { hash, receipt };
  }, [getWriteClient, network, requireReadClient]);

  const upsertOracle = useCallback((oracle: Oracle) => {
    if (activeKey.current !== cacheKey) return;
    setOracles((current) => {
      const next = current.some((item) => item.address.toLowerCase() === oracle.address.toLowerCase())
        ? current.map((item) => (item.address.toLowerCase() === oracle.address.toLowerCase() ? oracle : item))
        : [...current, oracle];
      saveCachedOracles(cacheKey, next);
      return next;
    });
  }, [cacheKey]);

  /** One read, retried with backoff when the RPC rate-limits (Studio: ~30 requests a minute). */
  const read = useCallback(async (address: Address, functionName: string, args: CalldataEncodable[] = []) => {
    if (!readReady) throw new Error(readConfigError || "Reads are not configured.");
    const client = requireReadClient();
    return withRetry(() => client.readContract({ address, functionName, args }));
  }, [readConfigError, readReady, requireReadClient]);

  const fetchOracle = useCallback(async (address: Address) => {
    const key = cacheKey;
    try {
      const result = await read(address, "get_dict");
      const oracle = normalizeOracle(address, result);
      upsertOracle(oracle);
      return oracle;
    } catch (error) {
      const message = normalizeReadError(network, error, "Unable to fetch oracle.");
      if (activeKey.current === key) setLastError(message);
      throw new Error(message);
    }
  }, [cacheKey, network, read, upsertOracle]);

  /** The on-chain attempt log (W4): works on every network, unlike Studio's tx history. */
  const fetchAttempts = useCallback(async (address: Address): Promise<OracleAttempt[]> => {
    const count = Number(await read(address, "get_attempt_count"));
    const indexes = Array.from({ length: Number.isFinite(count) ? count : 0 }, (_, index) => index);
    const settled = await mapSettledWithLimit(indexes, READ_CONCURRENCY, (index) => read(address, "get_attempt", [BigInt(index)]));
    return settled.map((outcome, index) => {
      if (outcome.status === "rejected") throw outcome.reason;
      return normalizeAttempt(outcome.value, index);
    });
  }, [read]);

  const refreshOracles = useCallback(async () => {
    if (!ready) {
      if (configError) setLastError(configError);
      return;
    }
    const key = cacheKey;
    setLoading(true);
    setLastError("");
    try {
      const result = await read(factoryAddress!, "get_contract_addresses");
      const addresses = Array.isArray(result) ? (result as Address[]) : [];
      const cached = loadCachedOracles(key);
      const cachedFor = (address: Address) => cached.find((item) => item.address.toLowerCase() === address.toLowerCase());
      // Final oracles never change: reuse the cached row instead of spending a request on it.
      const settled = await mapSettledWithLimit(addresses, READ_CONCURRENCY, async (address) => {
        const previous = cachedFor(address);
        if (isSettled(previous)) return previous;
        return normalizeOracle(address, await read(address, "get_dict"));
      });
      let unreadable = 0;
      const next = settled.map((outcome, index) => {
        if (outcome.status === "fulfilled") return outcome.value;
        const previous = cachedFor(addresses[index]);
        // Keep what we knew: a failed read is not a state change.
        if (previous) return previous;
        if (isTransientRpcError(outcome.reason)) {
          unreadable += 1;
          return { ...normalizeOracle(addresses[index], {}), status: "Unavailable" };
        }
        // Registered but not readable yet: the child deploy runs after the create tx finalizes.
        return { ...normalizeOracle(addresses[index], {}), deploying: true };
      });
      if (activeKey.current !== key) return;
      setOracles(next);
      saveCachedOracles(key, next.filter((oracle) => oracle.status !== "Unavailable"));
      if (unreadable > 0) {
        setLastError(`${unreadable} market${unreadable === 1 ? "" : "s"} could not be read: the ${network.label} RPC is busy or rate limiting. Refresh in a minute.`);
      }
    } catch (error) {
      // The cached rows stay on screen; only the error is new.
      if (activeKey.current === key) setLastError(normalizeReadError(network, error, "Unable to refresh markets."));
    } finally {
      setLoading(false);
    }
  }, [cacheKey, configError, factoryAddress, network, read, ready]);

  /** Find the oracle a create tx registered: newest registry entries owned by `owner`. */
  const findRegisteredOracle = useCallback(async (owner: Address, marketId: string): Promise<Address | null> => {
    const client = requireReadClient();
    const count = Number(await client.readContract({ address: factoryAddress!, functionName: "get_oracle_count", args: [] }));
    for (let index = count - 1; index >= Math.max(0, count - 20); index -= 1) {
      const entry = await client.readContract({ address: factoryAddress!, functionName: "get_oracle", args: [BigInt(index)] });
      const record = entry instanceof Map ? Object.fromEntries(entry) : (entry as Record<string, unknown>);
      if (String(record.owner ?? "").toLowerCase() === owner.toLowerCase() && record.prediction_market_id === marketId) {
        return record.address as Address;
      }
    }
    return null;
  }, [factoryAddress, requireReadClient]);

  const createOracle = useCallback(async (config: OracleConfig): Promise<CreateOracleResult> => {
    if (configError) throw new Error(configError);
    if (!factoryAddress) throw new Error(`Still connecting to the ${network.label} factory. Try again in a moment.`);
    const parsed = parseOracleConfig(config);
    if (!parsed.success) throw new Error(formatValidationError(parsed.error));

    const { kind, params } = oracleConfigToCreateParams(parsed.data);
    const marketId = String(params.get("prediction_market_id"));
    const { hash, receipt } = await sendWrite(
      { address: factoryAddress!, functionName: "create_oracle", args: [kind, params], value: 0n },
      "Unable to create this market. Check your wallet and try again.",
    );

    // create_oracle returns the address; the registry has it too. The deploy itself runs only
    // once this transaction is finalized, so the oracle shows as "deploying" until then.
    const oracleAddress = extractReturnedAddress(receipt) ?? (await findRegisteredOracle(walletAddress as Address, marketId));
    if (!oracleAddress) throw new Error("Market created, but its address was not found in the registry yet. Refresh the explorer in a minute.");

    upsertOracle({
      ...normalizeOracle(oracleAddress, {
        contract_version: "2.0.0",
        kind,
        prediction_market_id: marketId,
        title: parsed.data.title,
        description: parsed.data.description,
        potential_outcomes: parsed.data.potentialOutcomes,
        rules: parsed.data.rules,
        data_source_domains: parsed.data.dataSourceDomains,
        resolution_urls: parsed.data.resolutionURLs,
        resolution_date: parsed.data.resolutionDate,
        resolution_mode: parsed.data.resolutionMode,
        owner: walletAddress,
        resolve_policy: parsed.data.resolvePolicy,
        status: "Active",
      }),
      deploying: true,
    });

    return { oracleAddress, transactionHash: hash, kind, marketId };
  }, [configError, factoryAddress, findRegisteredOracle, network.label, sendWrite, upsertOracle, walletAddress]);

  /**
   * Poll a freshly created oracle until `get_dict` answers (deploy after finality). Resolves
   * with the oracle, or null when `signal` aborts.
   */
  const waitForDeployment = useCallback(async (address: Address, signal?: AbortSignal) => {
    while (!signal?.aborted) {
      try {
        const result = await requireReadClient().readContract({ address, functionName: "get_dict", args: [] });
        const oracle = normalizeOracle(address, result);
        upsertOracle(oracle);
        return oracle;
      } catch {
        await new Promise((resolve) => setTimeout(resolve, DEPLOY_POLL_MS));
      }
    }
    return null;
  }, [requireReadClient, upsertOracle]);

  /**
   * One resolution attempt. Keep `attemptKey` for retries of the same click: resending the
   * same key with the same evidence is a no-op on-chain.
   */
  const resolveOracle = useCallback(async (address: Address, evidenceUrl: string, attemptKey = newAttemptKey()) => {
    const { hash } = await sendWrite(
      { address, functionName: "resolve_with_attempt", args: [evidenceUrl.trim(), attemptKey], value: 0n },
      "Unable to submit this resolution. Check your wallet and try again.",
    );
    return { hash, attemptKey };
  }, [sendWrite]);

  /** Owner / public lifecycle actions: announce_void, cancel_void, execute_void, expire, set_anchor. */
  const callOracle = useCallback(async (address: Address, functionName: "announce_void" | "cancel_void" | "execute_void" | "expire" | "set_anchor", args: CalldataEncodable[] = []) => {
    const { hash } = await sendWrite({ address, functionName, args, value: 0n }, `Unable to call ${functionName}.`);
    return hash;
  }, [sendWrite]);

  /** Advisory SourceCheck read: the newest stored verdict for (url, claim), if any. */
  const readSourceVerdict = useCallback(async (url: string, claim: string) => {
    if (!network.sourceCheckAddress) return null;
    const raw = await requireReadClient().readContract({ address: network.sourceCheckAddress, functionName: "get_verdict", args: [url, claim] });
    const v = (raw instanceof Map ? Object.fromEntries(raw) : raw) as Record<string, unknown>;
    return { found: Boolean(v.found), status: String(v.status ?? ""), why: String(v.why ?? ""), checkedAt: String(v.checked_at ?? "") };
  }, [network.sourceCheckAddress, requireReadClient]);

  /** Run a SourceCheck `check(url, claim)` (a transaction; takes minutes). */
  const runSourceCheck = useCallback(async (url: string, claim: string) => {
    if (!network.sourceCheckAddress) throw new Error("SourceCheck is not configured on this network.");
    await sendWrite({ address: network.sourceCheckAddress, functionName: "check", args: [url, claim], value: 0n }, "Unable to run the source check.");
    return readSourceVerdict(url, claim);
  }, [network.sourceCheckAddress, readSourceVerdict, sendWrite]);

  return {
    network,
    ready,
    readReady,
    configError,
    readConfigError,
    factoryAddress,
    factoryChecking,
    invalidFactoryAddress,
    walletAddress,
    walletConnected,
    wrongNetwork,
    oracles,
    loading,
    lastError,
    setupNetwork,
    /** @deprecated v1 name */
    setupStudioNetwork: setupNetwork,
    refreshOracles,
    fetchOracle,
    fetchAttempts,
    createOracle,
    waitForDeployment,
    resolveOracle,
    callOracle,
    readSourceVerdict,
    runSourceCheck,
  };
}

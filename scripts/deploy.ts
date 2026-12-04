// Deploy the Intelligent Oracle v2 factory, or check that a network's GenVM loads the contracts.
//
//   npm run deploy        deploy IntelligentOracleFactory, then add every kind in dist/ (one tx each:
//                         a Bradbury transaction is capped at 32M gas, about 40 KB of payload)
//   npm run load-check    no key, no transaction: run each constructor on the network's GenVM
//
// Environment (names only; never commit values; see .env.example):
//   NETWORK       studionet (default) | localnet | testnetBradbury | testnetClarke
//   RPC_URL       chain RPC for writes (optional; defaults to the network's)
//   GENLAYER_RPC  GenLayer node RPC for reads and gen_call (optional; the Bradbury/Clarke chain
//                 RPC serves no gen_call, so Bradbury defaults to its public node RPC)
//   PRIVATE_KEY   0x-prefixed key of a funded account. Optional on Studio (ephemeral account)
//
// The contracts are the built single files in intelligent-contracts/dist/. Run
// `python3 intelligent-contracts/build.py` after changing intelligent-contracts/src/.

import { config } from "dotenv";
import { existsSync, readFileSync, writeFileSync } from "fs";
import { abi, createAccount, createClient, generatePrivateKey } from "genlayer-js";
import * as chains from "genlayer-js/chains";
import type { CalldataEncodable, GenLayerTransaction, TransactionHash } from "genlayer-js/types";
import path from "path";

config();

const DIST = path.join(__dirname, "..", "intelligent-contracts", "dist");
const FACTORY_FILE = "IntelligentOracleFactory.py";
// kind -> dist file. Keep in sync with KINDS in intelligent-contracts/build.py.
const KINDS: Record<string, string> = {
  web: "IntelligentOracleWeb.py",
  tweet_proxy: "IntelligentOracleTweetProxy.py",
};

// The app reads a per-network factory key (src/lib/genlayer-config.ts); the bare
// NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS belongs to the default network only.
const FACTORY_ENV_KEYS: Record<string, string> = {
  studionet: "NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS",
  localnet: "NEXT_PUBLIC_LOCALNET_FACTORY_ADDRESS",
  testnetBradbury: "NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS",
  testnetClarke: "NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS",
};
const ROOT_ENV_LOCAL = path.join(__dirname, "..", ".env.local");
const ZERO = "0x0000000000000000000000000000000000000001";
// create_oracle emits a deploy message carrying the kind's code plus the market's kwargs, and
// GenVM gives one transaction 30,600 bytes of messages; a kind above ~28 KB leaves no room for
// a market. (add_kind itself is capped at 32M gas, ~40 KB.) Checked before anything is sent,
// so no factory is orphaned. See intelligent-contracts/build.py.
const MAX_KIND_BYTES = 28_000;

const NETWORKS = ["studionet", "localnet", "testnetBradbury", "testnetClarke"] as const;
type NetworkName = (typeof NETWORKS)[number];
// Public GenLayer node RPCs for reads (gen_call). Clarke has none published yet.
const READ_RPC_DEFAULTS: Partial<Record<NetworkName, string>> = {
  testnetBradbury: "https://rpc.bradbury.genlayer.com",
};

const env = (name: string) => process.env[name]?.trim() || undefined;
const networkName = (env("NETWORK") ?? "studionet") as NetworkName;
if (!NETWORKS.includes(networkName)) die(`NETWORK must be one of ${NETWORKS.join(", ")}`);
const chain = chains[networkName];
const writeEndpoint = env("RPC_URL");
const readEndpoint = env("GENLAYER_RPC") ?? READ_RPC_DEFAULTS[networkName] ?? writeEndpoint;
const isStudio = networkName === "studionet" || networkName === "localnet";

function die(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function readDist(file: string): string {
  const full = path.join(DIST, file);
  if (!existsSync(full)) die(`${full} is missing; run python3 intelligent-contracts/build.py`);
  return readFileSync(full, "utf8");
}


async function rpc(method: string, params: unknown[]): Promise<any> {
  const url = readEndpoint ?? chain.rpcUrls.default.http[0];
  const res = await fetch(url, {
    method: "POST",
    headers: { "content-type": "application/json", "user-agent": "intelligent-oracle-deploy" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
  });
  const body = await res.json().catch(() => ({ error: { message: `HTTP ${res.status}` } }));
  if (body.error) throw new Error(body.error.message ?? JSON.stringify(body.error));
  return body.result;
}

// Networks with a fee policy reject transactions without explicit fees; where the policy is
// off (or the method does not exist) send none.
async function feesFor(estimate: () => Promise<any>): Promise<Record<string, unknown>> {
  try {
    const { distribution, feeValue, messageAllocations } = await estimate();
    return { fees: { distribution, feeValue, ...(messageAllocations ? { messageAllocations } : {}) } };
  } catch (e) {
    if (/method.*(not found|does not exist)/i.test(String((e as Error)?.message))) return {};
    throw e;
  }
}

function extractContractAddress(receipt: GenLayerTransaction): string {
  const decoded = receipt.txDataDecoded as { contractAddress?: string } | undefined;
  const candidate =
    decoded?.contractAddress ??
    (receipt.data as { contract_address?: string } | undefined)?.contract_address ??
    (receipt as { recipient?: string }).recipient;
  if (typeof candidate === "string" && candidate) return candidate;
  die(`could not extract the contract address from the receipt`);
}

function upsertEnvKey(filePath: string, key: string, value: string): void {
  const newLine = `${key}=${value}`;
  if (!existsSync(filePath)) {
    writeFileSync(filePath, `${newLine}\n`);
    return;
  }
  const content = readFileSync(filePath, "utf8");
  const escapedKey = key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const keyPattern = new RegExp(`^${escapedKey}=.*$`, "m");
  if (keyPattern.test(content)) {
    writeFileSync(filePath, content.replace(keyPattern, () => newLine));
  } else {
    const separator = content.length > 0 && !content.endsWith("\n") ? "\n" : "";
    writeFileSync(filePath, `${content}${separator}${newLine}\n`);
  }
}

const SAMPLE_COMMON = {
  prediction_market_id: "load-check",
  title: "Load check",
  description: "Constructor dry run.",
  potential_outcomes: ["Yes", "No"],
  rules: ["Yes if the page says so."],
  owner: ZERO,
};

const SAMPLE_KWARGS: Record<string, Record<string, CalldataEncodable>> = {
  web: { ...SAMPLE_COMMON, resolution_urls: ["https://example.com/"], resolution_date: "2030-01-01" },
  tweet_proxy: {
    ...SAMPLE_COMMON,
    resolution_date: "2030-01-01",
    target_handle: "example",
    evidence_proxy_url: "https://proxy.example.com/post?url={url}",
  },
};

async function loadCheckOne(label: string, code: string, args: CalldataEncodable[], kwargs?: Record<string, CalldataEncodable>) {
  if (networkName === "studionet") {
    const schema = await rpc("gen_getContractSchemaForCode", [Buffer.from(code).toString("hex")]);
    console.log(`ok: ${label}: studionet GenVM loaded it (${Object.keys(schema?.methods ?? {}).length} methods)`);
    return;
  }
  const data = abi.transactions.serialize([
    code,
    abi.calldata.encode(abi.calldata.makeCalldataObject(undefined, args, kwargs as any)),
    false,
  ]);
  const result = await rpc("gen_call", [
    { type: "deploy", from: ZERO, data, transaction_hash_variant: "latest-nonfinal" },
  ]);
  if (result?.status?.code !== 0) {
    die(`${label}: constructor did not return: ${JSON.stringify(result?.status ?? result).slice(0, 400)}`);
  }
  console.log(`ok: ${label}: ${networkName} GenVM loaded it and ran the constructor`);
}

async function loadCheck() {
  if (!readEndpoint && !isStudio) die(`no GenLayer node RPC for ${networkName}; set GENLAYER_RPC`);
  await loadCheckOne(FACTORY_FILE, readDist(FACTORY_FILE), [new Map()]);
  for (const [kind, file] of Object.entries(KINDS)) {
    await loadCheckOne(file, readDist(file), [], SAMPLE_KWARGS[kind]);
  }
}

async function deploy() {
  let privateKey = env("PRIVATE_KEY") as `0x${string}` | undefined;
  if (!privateKey) {
    if (!isStudio) die(`PRIVATE_KEY is required on ${networkName}`);
    privateKey = generatePrivateKey();
    console.log("Using an ephemeral account (Studio only).");
  }
  const account = createAccount(privateKey);
  const writer = createClient({ chain, account, ...(writeEndpoint ? { endpoint: writeEndpoint } : {}) });
  const reader = createClient({ chain, ...(readEndpoint ? { endpoint: readEndpoint } : {}) });

  const wait = async (hash: TransactionHash, what: string) => {
    console.log(`${what}: tx ${hash}`);
    const receipt = await reader.waitForTransactionReceipt({ hash, waitUntil: "decided", interval: 5_000, retries: 120 });
    const leader = receipt.consensus_data?.leader_receipt?.[0];
    if (leader && leader.execution_result && leader.execution_result !== "SUCCESS") {
      die(`${what} failed: ${String(leader.execution_result)}`);
    }
    return receipt;
  };

  for (const file of Object.values(KINDS)) {
    const bytes = Buffer.byteLength(readDist(file));
    if (bytes > MAX_KIND_BYTES) die(`${file} is ${bytes} bytes; a kind must stay under ${MAX_KIND_BYTES} (30,600-byte message cap)`);
  }

  console.log(`Deploying ${FACTORY_FILE} to ${networkName}`);
  const deployFees = await feesFor(() => writer.estimateTransactionFees());
  const deployHash = (await writer.deployContract({
    code: readDist(FACTORY_FILE),
    args: [new Map()],
    ...deployFees,
  })) as TransactionHash;
  const address = extractContractAddress(await wait(deployHash, "deploy factory")) as `0x${string}`;
  console.log(`Factory: ${address}`);

  for (const [kind, file] of Object.entries(KINDS)) {
    const args: CalldataEncodable[] = [kind, readDist(file)];
    const fees = await feesFor(() => writer.estimateTransactionFees());
    const hash = (await writer.writeContract({ address, functionName: "add_kind", args, value: 0n, ...fees })) as TransactionHash;
    await wait(hash, `add_kind ${kind}`);
  }

  try {
    const kinds = await reader.readContract({ address, functionName: "get_kinds", args: [] });
    console.log(`Verified: kinds ${JSON.stringify(kinds)}`);
  } catch (err) {
    console.warn("Could not read get_kinds yet:", (err as Error).message);
  }

  const envKey = FACTORY_ENV_KEYS[networkName];
  upsertEnvKey(ROOT_ENV_LOCAL, envKey, address);
  console.log(`Wrote ${envKey} to ${ROOT_ENV_LOCAL}`);
  console.log(`Account: ${account.address}`);
}

const command = process.argv[2] ?? "deploy";
const commands: Record<string, () => Promise<void>> = { deploy, "load-check": loadCheck };
if (!commands[command]) die(`unknown command ${command}; use deploy or load-check`);
commands[command]().catch((err) => {
  console.error(err);
  process.exit(1);
});

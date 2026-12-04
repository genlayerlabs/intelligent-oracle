import {
  deployCallKey,
  encodeInternalMessageFeeParams,
  MessageType,
  type createClient,
} from "genlayer-js";

type GenLayerClient = ReturnType<typeof createClient>;
type WriteFeeCall = Parameters<GenLayerClient["estimateTransactionFeesForWrite"]>[0];
type Estimate = Awaited<ReturnType<GenLayerClient["estimateTransactionFees"]>>;
export type WriteFees = { fees?: { distribution: Estimate["distribution"]; feeValue: bigint; messageAllocations?: Estimate["messageAllocations"] } };

/**
 * Fee parameters for the oracle deploy message `create_oracle` emits. They match what a
 * Bradbury node assumes for an unfunded deploy message (300/300 time units, 1 GEN execution
 * budget, one rotation), with the price caps' headroom. The budget is the fee value of these
 * parameters (~2 GEN on 2026-12-04); unused budget is refunded.
 */
export const ORACLE_DEPLOY_MESSAGE_FEE_PARAMS = {
  leaderTimeunitsAllocation: 300n,
  validatorTimeunitsAllocation: 300n,
  appealRounds: 0n,
  executionBudgetPerRound: 1_000_000_000_000_000_000n,
  rotations: [1n],
  maxPriceGenPerTimeUnit: 2n,
  storageFeeMaxGasPrice: 300_000_000n,
  receiptFeeMaxGasPrice: 12_000_000n,
};

const pick = ({ distribution, feeValue, messageAllocations }: Estimate): WriteFees => ({
  fees: { distribution, feeValue, ...(messageAllocations?.length ? { messageAllocations } : {}) },
});

function errorText(error: unknown): string {
  const record = error as { message?: unknown; details?: unknown } | null;
  return `${String(record?.message ?? error ?? "")} ${String(record?.details ?? "")}`;
}

/** The node has no fee estimator at all (policy off, older Studio): send no fees. */
export const isMissingEstimator = (error: unknown) => /method.*(not found|does not exist)/i.test(errorText(error));

/**
 * The node could not simulate the call. The public Bradbury node answers a simulated
 * web/LLM write with a bare "Internal error" (2026-12-04), so resolve and SourceCheck writes
 * fall back to the fee policy's default budget.
 */
export const isSimulationUnavailable = (error: unknown) =>
  /internal error/i.test(errorText(error)) || isNodeWebFailure(error);

/**
 * The simulating node could not reach a page the call fetches: its web module answered the
 * request with an error (`"name":"web"` … `"response":{"UserError"`, e.g. SENDING_REQUEST).
 * That says nothing about the validators, which fetch on their own (2026-12-04: the public
 * Bradbury node could not reach publish.x.com), so the write is still sent and the chain
 * decides. A revert from the contract itself, or a page the node did reach, still blocks.
 */
export const isNodeWebFailure = (error: unknown) =>
  /"name":"web","question":[^]*?"response":\{"UserError"/.test(errorText(error));

/**
 * Fees for a write. `estimate` is estimateTransactionFeesForWrite on a client whose endpoint is
 * a GenLayer node (gen_call). When the call emits a deploy message (`deploysChild`) and the
 * estimate did not fund one, a deploy-message allocation is added: Bradbury's gen_call reports
 * no fee accounting, so without it the child deploy is unfunded and `create_oracle` finishes
 * with an error. Reverts found by the simulation are rethrown for the caller to decode.
 */
export async function estimateWriteFees(
  client: Pick<GenLayerClient, "estimateTransactionFeesForWrite" | "estimateTransactionFees">,
  call: WriteFeeCall,
  options: { deploysChild?: boolean } = {},
): Promise<WriteFees> {
  let estimate: Estimate;
  try {
    estimate = await client.estimateTransactionFeesForWrite(call);
  } catch (error) {
    if (isMissingEstimator(error)) return {};
    if (!isSimulationUnavailable(error)) throw error;
    estimate = await client.estimateTransactionFees();
  }
  if (!options.deploysChild || estimate.messageAllocations?.length) return pick(estimate);
  const child = await client.estimateTransactionFees(ORACLE_DEPLOY_MESSAGE_FEE_PARAMS);
  const funded = await client.estimateTransactionFees({
    executionBudgetPerRound: estimate.distribution.executionBudgetPerRound,
    messageAllocations: [
      {
        messageType: MessageType.Internal,
        onAcceptance: false, // the factory deploys on="finalized"
        recipient: "0x0000000000000000000000000000000000000000",
        callKey: deployCallKey(),
        budget: child.feeValue,
        feeParams: encodeInternalMessageFeeParams(ORACLE_DEPLOY_MESSAGE_FEE_PARAMS),
      },
    ],
  });
  return pick(funded);
}

/** Status names genlayer-js counts as decided although the transaction may still rotate. */
const ROUND_TIMEOUTS = new Set(["LEADER_TIMEOUT", "VALIDATORS_TIMEOUT"]);
const STATUS_NAMES: Record<string, string> = { "5": "ACCEPTED", "6": "UNDETERMINED", "7": "FINALIZED", "8": "CANCELED", "11": "VALIDATORS_TIMEOUT", "12": "LEADER_TIMEOUT" };

export function receiptStatusName(receipt: unknown): string {
  const record = (receipt ?? {}) as { statusName?: unknown; status?: unknown };
  if (typeof record.statusName === "string" && record.statusName) return record.statusName;
  return STATUS_NAMES[String(record.status ?? "")] ?? String(record.status ?? "");
}

type ReceiptClient = Pick<GenLayerClient, "waitForTransactionReceipt">;
type Receipt = Awaited<ReturnType<GenLayerClient["waitForTransactionReceipt"]>>;

/**
 * Wait until consensus decides a transaction. genlayer-js counts LEADER_TIMEOUT and
 * VALIDATORS_TIMEOUT as decided, but on Bradbury a timed-out round rotates to a new leader
 * (2026-12-04: a tweet resolve hit LEADER_TIMEOUT after 8 s, then was ACCEPTED in round 2).
 * Keep polling through those states for up to `timeoutGraceMs`.
 */
export async function waitForDecision(
  client: ReceiptClient,
  hash: Parameters<GenLayerClient["waitForTransactionReceipt"]>[0]["hash"],
  { interval, retries, timeoutGraceMs = 10 * 60_000, sleep = (ms: number) => new Promise((r) => setTimeout(r, ms)) }:
    { interval: number; retries: number; timeoutGraceMs?: number; sleep?: (ms: number) => Promise<unknown> },
): Promise<Receipt> {
  const started = Date.now();
  for (;;) {
    const receipt = await client.waitForTransactionReceipt({ hash, waitUntil: "decided", interval, retries });
    if (!ROUND_TIMEOUTS.has(receiptStatusName(receipt)) || Date.now() - started >= timeoutGraceMs) return receipt;
    await sleep(interval);
  }
}

/**
 * The tagged revert message a testnet receipt carries in `eqBlocksOutputs` (calldata-encoded
 * equivalence outputs), e.g. "[TRANSIENT] evidence proxy returned HTTP 404". Null if none.
 */
export function revertFromEqOutputs(receipt: unknown): string | null {
  const hex = (receipt as { eqBlocksOutputs?: unknown } | null)?.eqBlocksOutputs;
  if (typeof hex !== "string" || !/^0x[0-9a-fA-F]+$/.test(hex)) return null;
  const bytes = new Uint8Array((hex.length - 2) >> 1);
  for (let i = 0; i < bytes.length; i += 1) bytes[i] = parseInt(hex.slice(2 + i * 2, 4 + i * 2), 16);
  const text = new TextDecoder("utf-8").decode(bytes);
  const match = /\[(?:EXPECTED|EXTERNAL|TRANSIENT|LLM_ERROR)\][^\x00-\x1f]*/.exec(text);
  return match ? match[0].trim() : null;
}

/**
 * Why a decided transaction failed, or null when it succeeded. Studio receipts carry the
 * leader receipt (`consensus_data.leader_receipt[0].execution_result`); testnet receipts carry
 * only `txExecutionResultName` (FINISHED_WITH_RETURN / FINISHED_WITH_ERROR) and no revert text.
 */
export function failedExecution(receipt: unknown): string | null {
  const record = (receipt ?? {}) as { consensus_data?: { leader_receipt?: unknown }; txExecutionResultName?: unknown };
  const consensus = record.consensus_data;
  const leader = Array.isArray(consensus?.leader_receipt) ? consensus?.leader_receipt[0] : consensus?.leader_receipt;
  if (leader && typeof leader === "object") {
    const execution = String((leader as Record<string, unknown>).execution_result ?? "").toUpperCase();
    if (execution && execution !== "SUCCESS") {
      try {
        return JSON.stringify(leader, (_key, value) => (typeof value === "bigint" ? value.toString() : value));
      } catch {
        return execution;
      }
    }
    if (execution === "SUCCESS") return null;
  }
  const status = receiptStatusName(receipt);
  if (ROUND_TIMEOUTS.has(status)) {
    return `Consensus has not decided yet (${status}): the network is still rotating leaders. Check the oracle again in a few minutes.`;
  }
  const name = typeof record.txExecutionResultName === "string" ? record.txExecutionResultName : "";
  if (name && name !== "FINISHED_WITH_RETURN" && name !== "NOT_VOTED") {
    return revertFromEqOutputs(receipt) ?? `The contract finished with an error (${name}).`;
  }
  return null;
}

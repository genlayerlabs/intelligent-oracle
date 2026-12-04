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
export const isSimulationUnavailable = (error: unknown) => /internal error/i.test(errorText(error));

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
  const name = typeof record.txExecutionResultName === "string" ? record.txExecutionResultName : "";
  if (name && name !== "FINISHED_WITH_RETURN" && name !== "NOT_VOTED") {
    return `The contract finished with an error (${name}).`;
  }
  return null;
}

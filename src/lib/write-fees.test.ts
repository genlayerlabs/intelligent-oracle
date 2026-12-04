import { deployCallKey } from "genlayer-js";
import { describe, expect, it, vi } from "vitest";
import { estimateWriteFees, failedExecution, receiptStatusName, revertFromEqOutputs, waitForDecision } from "./write-fees";

const distribution = { executionBudgetPerRound: 1_000n, totalMessageFees: 0n } as never;
const estimate = (feeValue: bigint, extra: Record<string, unknown> = {}) => ({ distribution, feeValue, policy: {}, ...extra }) as never;
const call = { address: "0x0000000000000000000000000000000000000001", functionName: "create_oracle", args: [], value: 0n } as never;

function client(forWrite: () => Promise<unknown>) {
  return {
    estimateTransactionFeesForWrite: vi.fn(forWrite),
    estimateTransactionFees: vi.fn(async (opts?: { messageAllocations?: unknown[] }) =>
      opts?.messageAllocations ? estimate(9n, { messageAllocations: opts.messageAllocations }) : estimate(opts ? 2n : 1n),
    ),
  } as never as Parameters<typeof estimateWriteFees>[0] & {
    estimateTransactionFees: ReturnType<typeof vi.fn>;
  };
}

describe("estimateWriteFees", () => {
  it("passes a plain estimate through", async () => {
    const c = client(async () => estimate(5n));
    expect(await estimateWriteFees(c, call)).toEqual({ fees: { distribution, feeValue: 5n } });
  });

  it("funds the deploy message when the estimate did not (Bradbury)", async () => {
    const c = client(async () => estimate(5n));
    const fees = await estimateWriteFees(c, call, { deploysChild: true });
    expect(fees.fees?.feeValue).toBe(9n);
    const [allocation] = fees.fees?.messageAllocations ?? [];
    expect(allocation).toMatchObject({ messageType: 1, onAcceptance: false, callKey: deployCallKey(), budget: 2n });
  });

  it("keeps an estimate that already funds messages (Studio)", async () => {
    const funded = [{ messageType: 1, budget: 7n }];
    const c = client(async () => estimate(5n, { messageAllocations: funded }));
    const fees = await estimateWriteFees(c, call, { deploysChild: true });
    expect(fees.fees?.messageAllocations).toBe(funded);
    expect(c.estimateTransactionFees).not.toHaveBeenCalled();
  });

  it("falls back to the policy default when the node cannot simulate", async () => {
    const c = client(async () => {
      throw Object.assign(new Error("An internal error was received."), { details: "Internal error" });
    });
    expect(await estimateWriteFees(c, call)).toEqual({ fees: { distribution, feeValue: 1n } });
  });

  it("falls back when the simulating node could not reach a fetched page", async () => {
    const details =
      'execution failed: user error: stdout "", stderr "", logs [{"message":"answer from module","name":"web","question":{"Request":[{"url":"https://publish.x.com/oembed?url=x"}]},"response":{"UserError":{"causes":["SENDING_REQUEST"]}}}]: genvm execution error';
    const c = client(async () => { throw Object.assign(new Error("Missing or invalid parameters."), { details }); });
    expect(await estimateWriteFees(c, call)).toEqual({ fees: { distribution, feeValue: 1n } });
  });

  it("still rethrows a contract revert the node simulated after a successful fetch", async () => {
    const details =
      'execution failed: user error: stdout "", logs [{"message":"answer from module","name":"web","response":{"Ok":{"status":404}}}]: genvm execution error';
    const c = client(async () => { throw Object.assign(new Error("Missing or invalid parameters."), { details }); });
    await expect(estimateWriteFees(c, call)).rejects.toThrow("Missing or invalid parameters.");
  });

  it("sends no fees without an estimator and rethrows anything else", async () => {
    expect(await estimateWriteFees(client(async () => { throw new Error("the method gen_call does not exist"); }), call)).toEqual({});
    await expect(estimateWriteFees(client(async () => { throw new Error("execution failed"); }), call)).rejects.toThrow("execution failed");
  });
});

describe("failedExecution", () => {
  it("reads the Studio leader receipt", () => {
    expect(failedExecution({ consensus_data: { leader_receipt: [{ execution_result: "SUCCESS" }] } })).toBeNull();
    expect(failedExecution({ consensus_data: { leader_receipt: [{ execution_result: "ERROR", result: "x" }] } })).toContain("ERROR");
  });

  it("reads the testnet execution result name", () => {
    expect(failedExecution({ txExecutionResultName: "FINISHED_WITH_RETURN" })).toBeNull();
    expect(failedExecution({ txExecutionResultName: "FINISHED_WITH_ERROR" })).toContain("FINISHED_WITH_ERROR");
    expect(failedExecution({})).toBeNull();
  });
});

// eqBlocksOutputs of Bradbury tx 0x9d53d2c9… (2026-12-04): the proxy answered 404.
const EQ_404 = "0x0e076e645f6f7574730dfb0201e4025b5452414e5349454e545d2065766964656e63652070726f78792072657475726e6564204854545020343034";

describe("testnet receipts", () => {
  it("decodes the tagged revert from eqBlocksOutputs", () => {
    expect(revertFromEqOutputs({ eqBlocksOutputs: EQ_404 })).toBe("[TRANSIENT] evidence proxy returned HTTP 404");
    expect(revertFromEqOutputs({ eqBlocksOutputs: "0x" })).toBeNull();
    expect(revertFromEqOutputs({})).toBeNull();
    expect(failedExecution({ txExecutionResultName: "FINISHED_WITH_ERROR", eqBlocksOutputs: EQ_404 })).toBe(
      "[TRANSIENT] evidence proxy returned HTTP 404",
    );
  });

  it("names the status from the number when statusName is missing", () => {
    expect(receiptStatusName({ status: 12 })).toBe("LEADER_TIMEOUT");
    expect(receiptStatusName({ statusName: "ACCEPTED", status: 5 })).toBe("ACCEPTED");
  });

  it("does not report a timed-out round as success", () => {
    expect(failedExecution({ status: 12, txExecutionResultName: "NOT_VOTED" })).toContain("LEADER_TIMEOUT");
  });

  it("keeps waiting through a leader timeout until the round is decided", async () => {
    const receipts = [{ status: 12 }, { statusName: "VALIDATORS_TIMEOUT" }, { statusName: "ACCEPTED", txExecutionResultName: "FINISHED_WITH_RETURN" }];
    const client = { waitForTransactionReceipt: vi.fn(async () => receipts.shift()) } as never;
    const receipt = await waitForDecision(client, "0x1" as never, { interval: 1, retries: 1, sleep: async () => {} });
    expect(receiptStatusName(receipt)).toBe("ACCEPTED");
  });

  it("gives up after the grace period", async () => {
    const client = { waitForTransactionReceipt: vi.fn(async () => ({ status: 12 })) } as never;
    const receipt = await waitForDecision(client, "0x1" as never, { interval: 1, retries: 1, timeoutGraceMs: 0, sleep: async () => {} });
    expect(receiptStatusName(receipt)).toBe("LEADER_TIMEOUT");
  });
});

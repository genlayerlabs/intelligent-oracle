import { deployCallKey } from "genlayer-js";
import { describe, expect, it, vi } from "vitest";
import { estimateWriteFees, failedExecution } from "./write-fees";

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

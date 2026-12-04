import type { Address, TransactionHash } from "genlayer-js/types";
import type { UIMessage } from "ai";
import type { z } from "zod";
import type {
  OracleConfig,
  oracleConfigCandidateSchema,
  proposeOracleConfigOutputSchema,
} from "@/lib/oracle-config";

export type { OracleConfig };
export type { Oracle, OracleAttempt, OracleAnalysis } from "@/lib/oracle-state";
export type OracleConfigCandidate = z.infer<typeof oracleConfigCandidateSchema>;
export type ProposeOracleConfigOutput = Omit<z.infer<typeof proposeOracleConfigOutputSchema>, "config"> & {
  config?: OracleConfig;
};

export type OracleTools = {
  proposeOracleConfig: {
    input: OracleConfigCandidate;
    output: ProposeOracleConfigOutput;
  };
};

export type OracleChatMessage = UIMessage<unknown, Record<string, unknown>, OracleTools>;

export interface CreateOracleResult {
  /** Predicted (and registry) address. The deploy runs once the create tx is finalized. */
  oracleAddress: Address;
  transactionHash: TransactionHash;
  kind: string;
  marketId: string;
}

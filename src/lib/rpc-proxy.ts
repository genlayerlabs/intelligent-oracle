// Methods the same-origin node RPC proxy forwards. Reads and simulations only: anything that
// sends, signs or administers is refused.
const ALLOWED_EXACT = new Set([
  "gen_call",
  "gen_getContractSchema",
  "gen_getContractSchemaForCode",
  "gen_getContractCode",
  "gen_getTransactionStatus",
  "gen_getTransactionReceipt",
  "gen_dbg_ping",
]);

const BLOCKED = /^(eth_send|eth_sign|personal_|admin_|debug_|miner_|sim_|txpool_|wallet_)/;

export function isAllowedProxyMethod(method: unknown): boolean {
  if (typeof method !== "string" || method.length > 64) return false;
  if (BLOCKED.test(method)) return false;
  if (ALLOWED_EXACT.has(method)) return true;
  return /^(eth_|net_|web3_)/.test(method);
}

# Live verification

## 2026-12-04 — Testnet Bradbury (Phase 3), v2 factory, app write path

- **Factory**: `0x167D709A7Ff5c821e340086579609ccE49C6e2f4` (v2, minified `dist/`), deployed by
  `NETWORK=testnetBradbury npm run deploy`: deploy `0xa69f1e9bb80cb80f8e0fecf3960a0ea9793b07f6aa1fb24e1c9fce7281cf5176`,
  `add_kind web` `0xbea129fe48ce934cca1bd5a5bb3734c5f981698c2a777ec49acbf3df7e2412cc`,
  `add_kind tweet_proxy` `0x3364fd2427665fe2b1abda9508cb558ffff0fb68852b02e3af5f70fa2e0f2cd8`.
  82 s for the three to ACCEPTED, ~0.004 GEN each. All three FINALIZED ~30 min later.
- **SourceCheck** (advisory, separate repo): `0x37B9D9c8A0256679cF2808a1227E4157d7e5BF54`.
- **Sender**: a testnet-only dev wallet, `0xaDFb4bfB58dbD1F1e239bCFAFb669fDeE669b4b2`.
- **Code path**: as on Studio (below): `parseOracleConfig` → `oracleConfigToCreateParams`, fees
  from `estimateWriteFees` (`src/lib/write-fees.ts`, what `useGenLayer().sendWrite` calls) on a
  client whose endpoint is the node RPC, `writeContract`, `waitForTransactionReceipt({ waitUntil:
  "decided" })`, `failedExecution`, `findRegisteredOracle`-style registry lookup, `newAttemptKey()`,
  `normalizeOracle`. Only the wallet was replaced by the local key, which sends through the
  chain RPC (`https://rpc.bradbury.genlayer.com` refuses `eth_sendRawTransaction`).

### What Bradbury needed (fixed in this branch)

| Problem | Seen as | Fix |
|---|---|---|
| A kind is ~41 KB; one transaction is capped at 32M gas (~790 gas per payload byte, ~40 KB) | `add_kind` estimate reverts with empty data | `build.py` minifies `dist/`; `deploy.ts` checks sizes before sending |
| GenVM gives a transaction 30,600 bytes of emitted messages; the oracle deploy message carries the kind's code plus the market's kwargs | `create_oracle` fee estimate fails: `consume_message_fee: insufficient funds`, bucket `submitted_messages`, cost 37,952 | minified kinds are ~27 KB, leaving ~2.5 KB for kwargs (`CONTRACT_API.md`) |
| Bradbury's `gen_call` reports no fee accounting, so `estimateTransactionFeesForWrite` funds no message | `create_oracle` ACCEPTED but `FINISHED_WITH_ERROR`, nothing registered (`0x24142d2dcca39488a4aaadb883316981510daaec5a59f02f544a9146463820c1`) | `estimateWriteFees` adds a deploy-message allocation (Internal, `onAcceptance: false`, `deployCallKey()`, budget = fee value of the default deploy-message parameters, 2.0000000000000085 GEN) |
| The public node cannot simulate a web/LLM write | resolve fee estimate: `Internal error` | fall back to the fee policy's default budget (it fits a resolve) |
| Testnet receipts carry no leader receipt | a failed create looked like success | `failedExecution` also reads `txExecutionResultName` |
| No return value in testnet receipts | `extractReturnedAddress` = null | the app's registry lookup (`findRegisteredOracle`) finds it |

A Mode 1 pool (`totalMessageFees` = 2.0000000000000085 GEN, no explicit allocation) also funds
the deploy (`0x6fdc17e06c45427cd430776b6af321966dd8656b788da712d71a587ab14c852d`); that is what
genswarms-oracle sends.

### Create, resolve, retry (`web`)

Market: "In what year was Python 3.12 first released?", outcomes `2022` / `2023` / `2024`,
source `https://www.python.org/downloads/`, resolution date 2026-12-04, `resolve_policy: anyone`.

| Step | Tx | Result | Latency |
|---|---|---|---|
| `create_oracle("web", …)` with the deploy-message allocation (fee value 2.004 GEN) | `0x5848686bb9f65406042ca3fe3c42eeb27a3be50780441c4935d87d86f60b6f04` | `FINISHED_WITH_RETURN`, 1 message; registry index 0 = `0x111616EC6595EEbEC45732F4EAd75a85C204570f` | ACCEPTED 20.8 s after submit; FINALIZED at the end of the 1,800 s decision window |
| oracle deploy (the message) | — | `get_dict` answers at the registry address: same market id, owner = sender, `Active` | 31 min after submit (38 s after the create finalized) |
| `resolve_with_attempt("", app:mx8yp79s:j3p4ou)` | `0x67d09b3172277c91ac6780fdac153a902be8b3fa5c7cbbb50f9966f661ee102b` | **Resolved**, outcome **2023** (correct), `get_outcome_code()` = **2**; ~0.004 GEN | ACCEPTED 56 s after submit |
| retry, same attempt key | `0x4ca5eb55ab4fbb2d74d3d1d9813004edaeab6c7a7c0e1e8c265abd24b6493feb` | no-op: still Resolved / 2023, `attempt_count` stays **1** | ACCEPTED 16 s |

Attempt 0 on chain: `source_url` `https://www.python.org/downloads/`, status `resolved`,
reasoning "The Active Python Releases table lists Python 3.12 with a first released date of
2023-10-02, so the year is 2023.", caller = sender.

Every transaction finalizes 1,800 s after it is accepted (the decision window, read from
`ConsensusData.getTransactionLifecycle`). The UI shows a new oracle as "deploying" for that
half hour.

Orphans from the debugging (no use, listed so nobody picks them up):
`0x3543f1ae6a1245F2C35C41F7764B6607BBed0280` (first factory: its `add_kind` reverted, then six
size probes registered truncated kinds), `0xf4Deed733a35E18DF6Aa18d39B18A0eE97A7F6b1`
(comment-stripped kinds, too large for `create_oracle`).

## 2026-12-04 — Studio (`studionet`), v2 factory, app write path

- **Factory**: `0x71AF97a9F5a040E033E1578270C10e4BEaDb27be` (v2, deployed by `scripts/deploy.ts`)
- **Sender**: throwaway ephemeral Studio account `0xd820d27627deD9C94dCB1b5e7d72C25B977b5C6C`
- **Code path**: market specs went through the app's `parseOracleConfig` →
  `oracleConfigToCreateParams`; every write used the same sequence as `useGenLayer().sendWrite`
  (`estimateTransactionFeesForWrite` incl. `messageAllocations` → `writeContract` →
  `waitForTransactionReceipt({ waitUntil: "decided", interval: 3000 })` → leader-receipt
  failure check → `parseRevert`), with attempt keys from `newAttemptKey()` and state read back
  through `normalizeOracle`. The harness replaced only the wallet with a local key.
- **Result**: Studio executes the v0.6 contracts end to end. No app bug found.

### Resolve a `web` market

Market: "In what year was Python 3.12 first released?", outcomes `2022` / `2023` / `2024`,
source `https://www.python.org/downloads/` (Active Python Releases table: 3.12 first
released 2023-10-02), resolution date 2026-12-04 (passed), `resolve_policy: anyone`.

| Step | Tx | Result |
|---|---|---|
| `create_oracle("web", …)` | `0xb9b6fcb8f20b062cbdb4cdba434b621fb465caeb8d032d9fde3ed128c55ce59e` | returned `0x6B3d4328a36D68a472D0BEf1b25b1c2CC0082b1F`; child answered `get_dict` (`Active`) after ~30 s |
| `resolve_with_attempt("", app:mx8inr02:4d149t)` | `0x76758de3dfa121d0fc0794d8e4bd11454f19b89b73986ad32089464dde9ae071` | status **Resolved**, outcome **2023** (correct), `get_outcome_code()` = **2** (index 1 + 1) |
| retry, same attempt key | `0xf90bdf354573531888c163ba8772883ff7df60eac8bc05be3b79bc33bd3d114e` | succeeded as a no-op: still Resolved / 2023, `attempt_count` stays **1** |

Attempt 0 as logged on-chain: `source_url` `https://www.python.org/downloads/`, status
`resolved`, outcome `2023`, reasoning "the 'First released' date for the 3.12 branch is
2023-10-02, making the year 2023", caller = sender.

### Announce and cancel a void

Market `0x24FE27714515A0d09a8688cBEe45A9F68a513527` (`web`, `allow_admin_void: true`,
`void_delay_seconds: 3600`), created in tx
`0x7db650c6cee38ff004dab5e3ef0746171bfa59b4244bd11fd9a346286159b0d4`.

| Step | Tx | Result |
|---|---|---|
| `announce_void(reason)` | `0xf799e746b2f29f8d701f009dc8e21ed5394c7719c8fe9f551e12dcda3f62b379` | status stays `Active`; `void_announced_at` 05:04:00Z, `void_executable_at` 06:04:00Z (+1 h), reason stored |
| `execute_void` before the delay | none (stopped at fee estimate) | `simulatedRevert` decoded `[EXPECTED] The void delay has not passed.`; no tx sent |
| `cancel_void()` | `0xf510c0bce97c248f109b9cc8c8689d49ec8790af6f1d6d09cb7bf10101a306c8` | `void_announced_at` cleared, status `Active`; `admin_log` has `void_announced` then `void_cancelled` |

Notes:

- The app's own date validation rejects a resolution date before today (UTC), so "already
  passed" on Studio means today's date (00:00 UTC).
- The `void_cancelled` admin-log entry repeats the announcement's reason (contract
  behaviour, harmless).
- Not covered: Clarke, `tweet_proxy` resolution, `expire` (Bradbury: see above).

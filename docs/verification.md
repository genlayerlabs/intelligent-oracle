# Live verification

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
- Not covered: Bradbury/Clarke fees live, `tweet_proxy` resolution, `expire`.

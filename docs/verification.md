# Live verification

## 2026-12-04 — Testnet Bradbury, `tweet_proxy` kind updated (`set_kind`)

Same factory (`0x167D709A7Ff5c821e340086579609ccE49C6e2f4`) and sender. `build.py --check`
passed before sending. `get_kind_code` showed `web` already matched `dist/IntelligentOracleWeb.py`
(26,936 bytes), so only `tweet_proxy` was replaced (26,280 → 26,785 bytes). `set_kind` used
the same path as `add_kind` in `scripts/deploy.ts`: default fees from `estimateTransactionFees()`,
sent through the chain RPC, waited for on the node RPC.

| Step | Tx | Result | Latency |
|---|---|---|---|
| `set_kind("tweet_proxy", dist/IntelligentOracleTweetProxy.py)` | `0x1af41bd0b70bbad4e17e2812516822995f8c04716e9e1ed0967e749121894a05` | `FINISHED_WITH_RETURN`; `get_kind_code("tweet_proxy")` equals the `dist/` file byte for byte (`web` unchanged, also equal). ~0.004 GEN | ACCEPTED 36 s; FINALIZED |
| `create_oracle("tweet_proxy", …)` C (same market as A/B, app code path) | `0xeba7d9f8ff09bcefd6c12f01dd507870dc091c898b26f161e3f698490b705af0` | `FINISHED_WITH_RETURN`; oracle C = `0xA496A9471c67E1f422EEF69710A1C89c87c7bcBc`, fee value 2.004 GEN (deploy-message allocation) | ACCEPTED 30 s; FINALIZED; child live 31 min after submit |
| C: resolve with another account's post under the target handle (`https://x.com/vercel/status/1585841080431321088`, a post by @elonmusk) | `0x177f75794cd0da55427161f6d9456f92d33670b387a600e1f761d53abc25776e` | `FINISHED_WITH_ERROR`, `MAJORITY_AGREE` 5/5; `eqBlocksOutputs` = `[EXTERNAL] evidence proxy reply does not name the target handle`. The model is never asked. Status stays `Active`, `attempt_count` 0 | ACCEPTED 25 s |

The oEmbed reply for that URL names `elonmusk` in `url`, `author_url` and `html`, and never
`vercel`, so the new check rejects it before the model runs. Oracle B, created from the old
code, returned `UNDETERMINED` for the same post. The public node again could not reach
publish.x.com during the fee simulation (`SENDING_REQUEST`), and the app fell back to the
default budget as intended.

## 2026-12-04 — Testnet Bradbury, `tweet_proxy` kind

Same factory (`0x167D709A7Ff5c821e340086579609ccE49C6e2f4`), sender and app code path as the
`web` run below. Spent 4.02 GEN, of which 4.00 GEN were the two create transactions' deploy
message allocations (the unused part is refunded).

- **Evidence proxy**: X's public oEmbed endpoint, `https://publish.x.com/oembed?url={url}`. It
  answers HTTP 200 with JSON holding the author (`author_name`, `author_url`) and the post
  text (`html`), and HTTP 404 for a post that does not exist. It is live, not an immutable
  snapshot: a deleted post stops resolving.
- **Market** (both oracles): "Did @vercel announce react-tweet in an original post?", outcomes
  `Yes` / `No`, `target_handle` `vercel`, `event_before_deadline` with deadline 2026-12-31,
  `no_event_outcome` `No`, `no_event_sentinel` `no-qualifying-post`, `anchor_required`
  false, `resolve_policy` `anyone`, `refund_after_seconds` 86400.

| Step | Tx | Result | Latency |
|---|---|---|---|
| `create_oracle("tweet_proxy", …)` A | `0x4bf5bfa255ccea766c42afdfd4554a08da63667ece62acd9c875ecc7834a8f6c` | `FINISHED_WITH_RETURN`; oracle A = `0x28FC158F1651B4C37d31D843AEC7207Af92960FE` | ACCEPTED 34 s; child live 31 min after submit |
| `create_oracle("tweet_proxy", …)` B | `0x6cbd864720f7ceff8caa0de3893093c4f3246a85e071254a56ed01f2d2ad11fc` | oracle B = `0x5d4d9A650329D86A91F50A3a105115901ee15e1D` | ACCEPTED 36 s; child live 31 min after submit |
| A: resolve with a post that does not exist (`…/vercel/status/1683920951807971328`) | `0x9d53d2c92e7f3cebd789375183acce10ad48a6193edf4b1b087d1002f4950ff6` | `FINISHED_WITH_ERROR`, 5/5 validators agree; `eqBlocksOutputs` = `[TRANSIENT] evidence proxy returned HTTP 404`. Status stays `Active`, `attempt_count` 0: the key stays free, retryable | ACCEPTED 20 s |
| A: resolve with the announcement (`https://x.com/vercel/status/1683920951807971329`) | `0x9796d83a1a3a9427300f5cd088abca4e74e98dffe8c0da26b8715850ff66adeb` | **Resolved `Yes`**, `get_outcome_code()` = **1**. Reasoning: "The captured post is an original announcement by @vercel that opens with 'Introducing `react-tweet`:' …" | round 1 LEADER_TIMEOUT after 8 s, ACCEPTED in round 2, 45 s after submit |
| A: retry, same attempt key | `0xa2d2a3ca27085c342b68dd833c4e0a4cc242a35fe144dfcf5cbfd0ada1e92151` | no-op: still Resolved / `Yes`, `attempt_count` stays 1 | ACCEPTED 16 s |
| B: resolve with another account's post under the target handle (`https://x.com/vercel/status/1585841080431321088`, a post by @elonmusk) | `0x8e4ddabf750e82a73fc71cc9d753b9edea731a340b0b3bd130c9a53f1a493261` | `UNDETERMINED` (status `Active`, attempt 0 recorded): "The captured post is by Elon Musk, not @vercel …" | ACCEPTED 30 s |
| B: `no_event_sentinel` before the deadline | none | the node's fee simulation reverts (the node gives no reason; the rule is `No-event resolution is only valid at or after the deadline.`); nothing sent, no cost | — |

What this run found, fixed in this branch:

- **The permalink's handle proves nothing.** X (and oEmbed) serve a post under any handle in
  its URL, so `x.com/vercel/status/<another account's post>` passes the contract's handle
  check. Here the model caught it because the rules said "A post by any other account does
  not count". The kind now requires the proxy reply to name `target_handle` (else
  `[EXTERNAL]`, before the model is asked) and tells the model to accept only a post the
  text shows was written by that account.
- **The public node cannot reach publish.x.com.** Its fee simulation failed with
  `SENDING_REQUEST` while the validators fetched the page. The app refused to send. It now
  falls back to the fee policy's default budget when the simulating node's web request
  failed; a revert from the contract itself still blocks.
- **LEADER_TIMEOUT counts as decided in genlayer-js.** The app returned after round 1 timed
  out and reported success while the resolve was still running. It now keeps waiting
  through LEADER_TIMEOUT / VALIDATORS_TIMEOUT (up to 10 min) and never reports one as success.
- **Testnet receipts carry the revert.** `eqBlocksOutputs` holds the tagged message; the app
  shows it instead of "finished with an error".

Oracles A and B ran the earlier `tweet_proxy` source. The factory now serves the fixed one
(`set_kind`, see the top of this file); oracles created before that keep the old code.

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
- Not covered: Clarke and `expire`. `tweet_proxy` on Bradbury: see the top of this file.

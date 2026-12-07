# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
contracts follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html) through
`contract_version` in `get_dict()`.

## [2.0.1] - 2026-12-07

Production configuration fixes for the v2 web app. No contract changes.

### Changed

- **Bradbury is the default network.** `public/oracle-meta.json` sets `defaultNetwork` to
  `testnetBradbury`, and the app uses it when `NEXT_PUBLIC_GENLAYER_NETWORK` is unset.
- **`oracle-meta.json` is the fallback for addresses.** The app bundles it at build time and
  uses its per-network `factoryAddress` and `sourceCheckAddress` when no env var is set for
  that network. A deployment with no GenLayer env works on Bradbury and Studio.
- **Studio v2 factory published.** `oracle-meta.json` lists
  `0x71AF97a9F5a040E033E1578270C10e4BEaDb27be` for `studionet`.
- **Legacy single-network variables are scoped.** `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS`
  (`NEXT_PUBLIC_IC_REGISTRY_ADDRESS`), `NEXT_PUBLIC_GENLAYER_RPC_URL` and
  `NEXT_PUBLIC_GENLAYER_READ_RPC_URL` apply to `NEXT_PUBLIC_GENLAYER_NETWORK`, or to
  `studionet` when it is unset, never to the bundled default. An RPC override whose host is a
  known RPC of another network is ignored, so Studio's URL can no longer become Bradbury's
  wallet RPC.

### Fixed

- **v1 factory guard.** A factory from the legacy variable is used only if it answers
  `get_oracle_count` (a view only the v2 factory has). A v1 factory is ignored with a console
  warning and the published v2 factory is used instead. The verdict is cached per session.
- **Oracle pages need no factory.** `/oracle/[address]` reads with only a read RPC, so a
  known oracle loads on any network with a node RPC.
- **No stale errors across networks.** Reads wait until `?network=` (or the stored choice) is
  applied, so a page opened with `?network=` never fetches from the default network first.
  A network switch clears the oracle page's errors and drops late answers from the previous
  network.
- **Studio rate limit.** The explorer reads at most 4 oracles at once, skips cached final
  oracles (Resolved/Void), and retries reads with backoff on HTTP 429 / rate-limit errors. A
  failed refresh keeps the cached rows instead of showing them as "Untitled / Deploying".
- **Assistant sources.** The prompt names the editorial topic picks that the sources
  catalogue currently marks blocked or rerouted.
- `public/skill.md` no longer shows Bradbury with `factoryAddress: null`.

## [2.0.0] - 2026-12-04

Intelligent Oracle v2: new contracts for GenVM v0.6 (Testnet Bradbury Phase 3 and Clarke),
a factory with pluggable kinds, and a web app ported to them. The ABI is in
[`intelligent-contracts/CONTRACT_API.md`](intelligent-contracts/CONTRACT_API.md); verdicts
and errors in
[`intelligent-contracts/VERDICTS_AND_ERRORS.md`](intelligent-contracts/VERDICTS_AND_ERRORS.md).

### Breaking changes / migration from v1

- **Contracts.** `IntelligentOracle.py` and the `Registry` factory are removed. v1 oracles
  stay where they are; v2 does not upgrade or read them. `public/oracle-meta.json` keeps the
  v1 Studio factory under `legacy`; the v2 app does not work with it.
- **GenVM runner.** The contracts depend on `py-genlayer:kzybg95x…` (GenVM v0.6.0-rc17)
  instead of `py-genlayer:1jb45aa8…`, and on the v0.6 SDK (`gl.contract.Contract`,
  `gl.vm.run_nondet`, `gl.nondet.web`, `gl.nondet.exec_prompt`). They do not deploy on a
  pre-v0.6 network. `intelligent-contracts/runner.json` is gone; the runner is pinned in
  each file's `Depends` header.
- **Deployable files moved.** Deploy `intelligent-contracts/dist/*.py`, built from
  `intelligent-contracts/src/` by `build.py`. Never edit `dist/` by hand.
- **Creating an oracle.** Use `create_oracle(kind, params)` with the constructor's
  parameters by name. `create_new_prediction_market(...)` (v1's eight positional
  arguments) still works and creates a `web` oracle with `resolve_policy="anyone"`, as v1
  behaved.
- **Who may resolve.** v1 let anyone resolve. A v2 oracle created with `create_oracle`
  defaults to `resolve_policy="owner"`, and the owner is the creator. Pass
  `resolve_policy: "anyone"` for v1 behaviour (the app does by default).
- **Resolving.** Keepers should call `resolve_with_attempt(evidence_url, attempt_key)`.
  `resolve(evidence_url)` still works with an automatic key. A failed attempt reverts with a
  tagged message instead of storing status `Error` with free text.
- **Resolution date.** `earliest_resolution_date` is now `resolution_date`; `get_dict()`
  still returns `earliest_resolution_date` with the same value. A market can instead treat
  it as a deadline (`resolution_mode: "event_before_deadline"`).
- **Outcomes.** 2–64 unique outcomes (case-insensitive); `UNDETERMINED` and `ERROR` are
  reserved words. A resolved outcome is stored with its canonical spelling.
- **Statuses.** `Void` is new and final. `Error` is no longer terminal.
- **Reading history.** The app reads the attempt log on chain (`get_attempt_count`,
  `get_attempt`) instead of `sim_getTransactionsForAddress`, which only Studio offered.
- **App configuration.** `NEXT_PUBLIC_GENLAYER_NETWORK` selects the default network.
  Per-network variables (`NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS`,
  `_SOURCE_CHECK_ADDRESS`, `NEXT_PUBLIC_{BRADBURY,CLARKE}_READ_RPC_URL`) are new.
  `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS` and `NEXT_PUBLIC_GENLAYER_RPC_URL` now apply to the
  default network only. A v1 factory address in them breaks the app: replace it with a v2
  factory.
- **Deploy script.** `scripts/` uses genlayer-js 2.2.0 and a `NETWORK` variable. It deploys
  an empty factory, then adds each kind with `add_kind`, and writes the per-network factory
  variable to `.env.local`.

### Added

#### Contracts

- **Kinds.** Each oracle kind is its own contract built from shared modules
  (`src/common`):
  - `web` resolves from web pages: `fixed_urls` (1–10 URLs, all read) or
    `domain_evidence_url` (one page per attempt on an allowed domain). Each page gets its
    own consensus verdict, and a second pass aggregates several pages. Unreadable pages
    are passed on as unavailable; the attempt reverts only if every page fails.
  - `tweet_proxy` resolves from one original post on X, read through an evidence proxy URL
    template (`https://…{url}…`). Before any fetch it checks the permalink's handle, an
    optional anchor post (`set_anchor`, owner, once: only newer posts count), and, in
    `event_before_deadline` mode, that the post id was minted before the deadline. X
    serves a post under any handle in its URL, so authorship is read from the proxy reply:
    a reply that does not name `target_handle` reverts `[EXTERNAL]`, and the model accepts
    only a post the text shows was written by that account. A non-200 or empty proxy reply
    reverts `[TRANSIENT]`. X's public oEmbed endpoint works as a proxy. An optional `no_event_sentinel`
    resolves to `no_event_outcome` at or after the deadline without fetching anything.
- **`dist/` build.** `build.py` inlines `src/` into three self-contained deployable files
  (`IntelligentOracleFactory.py`, `IntelligentOracleWeb.py`,
  `IntelligentOracleTweetProxy.py`) and minifies them with python-minifier (names,
  annotations and strings kept). A kind is about 27 KB, under Bradbury's 32M-gas
  transaction cap and its 30,600-byte message cap. `build.py --check` fails when `dist/` is
  stale.
- **Factory** (`IntelligentOracleFactory`):
  - `create_oracle(kind, params)` validates the common parameters, deploys the kind with
    the caller as `owner` (the child deploy runs when the creating transaction is
    finalized) and returns the predicted address.
  - Kinds are templates held by the factory: `add_kind(kind, code)` and
    `set_kind(kind, code)` (owner only). Changing a kind affects only oracles created
    afterwards. The constructor accepts an empty kinds map, so kinds are added one per
    transaction.
  - Registry views `get_oracle_count()`, `get_oracle(index)`, `get_kinds()`,
    `get_kind_code(kind)`, `get_owner()`, and `transfer_ownership(new_owner)`.
- **Resolve policies**, fixed at creation: `owner`, `allowlist` (`resolvers`), `anyone`,
  `anyone_after_grace` (`resolvers` at any time, everyone after
  `resolution_date + grace_seconds`). The owner can always resolve. No policy bypasses
  `not_before_date`.
- **Resolution modes**: `not_before_date` (default for `web`) and `event_before_deadline`
  (default for `tweet_proxy`) with a `no_event_outcome`. For `web`, a `no_event_outcome`
  verdict before the deadline is held as `UNDETERMINED`.
- **Idempotent attempts.** `resolve_with_attempt(evidence_url, attempt_key)` records one
  attempt per key. Repeating a recorded key with the same evidence is a no-op, so a keeper
  can retry after a timeout; with different evidence it reverts. A reverted attempt leaves
  its key free.
- **Attempt log.** Every completed attempt is stored on chain (`attempt_key`,
  `evidence_url`, `source_url`, `outcome`, `status`, `analysis`, `evidence_text`,
  `recorded_at`, `caller`) and read with `get_attempt_count()` / `get_attempt(i)`.
- **Error taxonomy.** Every revert starts with a tag that tells validators how to agree
  and callers whether to retry: `[EXPECTED]` (business rule), `[EXTERNAL]` (the outside
  world answered unusably), `[TRANSIENT]` (network, empty page, non-200 proxy reply),
  `[LLM_ERROR]` (unusable model reply; the leader rotates).
- **Consensus.** Custom leader/validator functions with `gl.vm.run_nondet`: validators
  rerun the fetch and the model call and agree only on the same normalized outcome.
  Creator, caller and fetched text enter prompts as escaped data, never as instructions.
- **Void and expiry.**
  - `allow_admin_void` with `void_delay_seconds`: the owner calls `announce_void(reason)`,
    can `cancel_void()`, and calls `execute_void()` after the delay. A resolution that lands
    first wins.
  - `refund_after_seconds`: anyone may call `expire()` once
    `resolution_date + refund_after_seconds` has passed without a final outcome.
  - Both end in status `Void` with outcome `UNDETERMINED`, `void_kind` `admin` or
    `expired`, and an `admin_log`.
- **`get_outcome_code()`** for EVM consumers: `0` pending, `1…N` the resolved outcome's
  index plus one, `2**128 - 1` void. It fits a `uint128`; `get_dict()["outcome_code"]`
  holds the same value.
- **Statuses**: `Active` (no final outcome; `UNDETERMINED` after an attempt), `Error` (the
  last verdict was `ERROR` or unlisted; resolving again is allowed), `Resolved` (final),
  `Void` (final, no winner, refund).
- **Tests and CI.** Direct-mode suites (genlayer-test 0.30.2, GenVM v0.6.0-rc17) for both
  kinds, the factory, policies, attempts, void, expiry, outcome code, consensus, prompt
  fencing and the build. `.github/workflows/contracts.yml` runs `build.py --check`,
  `genvm-lint check` on every `dist/` file and the tests.

#### App

- **Networks.** Studio, Testnet Bradbury, Testnet Clarke and localnet, with a header switch
  and per-network factory, read RPC and SourceCheck configuration. Bradbury support covers
  its chain RPC for writes and the node RPC for `gen_call` reads.
- **RPC proxy.** `/api/genlayer-rpc/[network]`, a same-origin, read-only proxy to the node
  RPC (which sends no CORS headers). Send and sign methods are refused.
- **Write fees.** `src/lib/write-fees.ts` estimates fees per call with
  `estimateTransactionFeesForWrite`. `create_oracle` also gets a deploy-message allocation
  (about 2 GEN, unused part refunded), because Bradbury's `gen_call` reports no fee
  accounting. When the node cannot simulate a web or model write, the fee policy's default
  budget is used, as it is when the simulating node's own web request fails (the public
  Bradbury node cannot reach every host the validators can). Other simulated reverts show a
  readable message and nothing is sent.
- **Testnet receipts.** Failures are detected from `txExecutionResultName` and their tagged
  revert is decoded from `eqBlocksOutputs`. A round that ends in `LEADER_TIMEOUT` or
  `VALIDATORS_TIMEOUT` is not treated as decided: the app keeps waiting while the network
  rotates leaders.
- **Create and resolve flow.** `create_oracle(kind, params)`; the new address comes from
  the return value or the registry, shown as deploying until it is finalized.
  `resolve_with_attempt` with generated attempt keys.
- **Detail page.** Attempt history, verdict sources, policy, owner void controls,
  `expire`, `set_anchor` for posts on X, and the outcome code.
- **Wizard.** Kind (web or post on X), 2–64 outcomes, resolution mode and no-event outcome,
  tweet fields, and settlement (policy, resolvers, grace, owner void, refund window).
- **Market lint.** `src/lib/lint`, dependency-free, shared by the wizard, `/api/chat` and
  agents: contract limits plus drafting rules (silent refund, outcome coverage, public
  verifiability, deepest stable URL, 3–5 primary domains, deny-list, original posts only,
  timing). Results show in a lint panel with the source catalogue.
- **SourceCheck panel** (advisory), when a SourceCheck address is configured.
- **Assistant.** The prompt is rewritten for v2 and the chat tool runs the same lint.
  `EVIDENCE_PROXY_URL_TEMPLATE` sets a default evidence proxy for posts on X.

#### Docs

- `intelligent-contracts/CONTRACT_API.md` (ABI), `VERDICTS_AND_ERRORS.md` and a rewritten
  contracts README.
- `docs/rule-writing-guide.md`, `docs/market-spec.schema.json` (also served from
  `public/`) and sample specs in `docs/samples/`, checked by a test.
- `docs/verification.md`: live runs on Studio and Bradbury, with transaction hashes.
- `INTEGRATIONS.md`: every connection the app and scripts make.
- `public/skill.md` and the `/docs` page rewritten for v2. README, AGENTS.md, CLAUDE.md
  and the `.claude` skills updated.
- `scripts/`: `npm run load-check` runs every constructor on a network with `gen_call`,
  without a key or a transaction.

### Changed

- **GenVM v0.6 migration.** The contracts target GenVM v0.6.0-rc17, the version node
  v0.6.1 runs on Bradbury Phase 3 and Clarke. The app and `scripts/` use genlayer-js 2.2.0,
  the first release with the Phase 3 chains.
- `public/oracle-meta.json` lists a factory per network (Bradbury:
  `0x167D709A7Ff5c821e340086579609ccE49C6e2f4`) and keeps the v1 factory under `legacy`.

### Removed

- The v1 `IntelligentOracle.py`, the `Registry` factory and `runner.json`.
- The stale `test/` seed scripts and v1 tests, replaced by `tests/direct`.
- `sim_getTransactionsForAddress` history reads (`src/lib/transactions.ts`).


# Intelligent Oracle v2: contract API

This is the public ABI of the v2 contracts. Clients depend on it: the web app, the runner
(keeper) and coding agents using `public/skill.md`. Change it only together with
those clients, and record the change here.

- Runner: `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0` (GenVM
  v0.6.0-rc17, which node v0.6.1 runs on Bradbury Phase 3 and Clarke).
- Deployable files: `dist/IntelligentOracleFactory.py`, `dist/IntelligentOracleWeb.py`
  (kind `web`), `dist/IntelligentOracleTweetProxy.py` (kind `tweet_proxy`). They are built
  from `src/` by `build.py`; see [README.md](README.md).
- Error messages and verdicts: [VERDICTS_AND_ERRORS.md](VERDICTS_AND_ERRORS.md).
- `contract_version` in `get_dict()` is `2.0.0`.

Types below are GenLayer calldata types. `str` addresses are `0x` hex. Integers are
arbitrary-size (`int`); JavaScript clients receive them as `bigint`.

## Factory: `IntelligentOracleFactory`

The factory holds one oracle source per **kind** and a registry of the oracles it created.
Each oracle is a fixed contract once deployed; changing a kind affects only oracles created
afterwards.

### Constructor

| Param | Type | Notes |
|---|---|---|
| `kinds` | `dict[str, str]` | kind name → oracle source. Optional (default `{}`). The deployer becomes the factory owner |

A Bradbury transaction is capped at 32M gas. The consensus contract stores the calldata, at
about 790 gas a byte, so one call carries roughly 40 KB (measured 2026-12-04: a 39.8 KB
`add_kind` estimates at 31.6M gas, a 40.9 KB one reverts with empty data). The factory plus
all kinds does not fit; `scripts/deploy.ts` deploys the factory empty and adds each kind with
`add_kind`.

The tighter cap is on `create_oracle`: GenVM gives one transaction **30,600 bytes** for the
messages it emits, and the child deploy message carries the kind's code plus the market's
kwargs. `build.py` minifies `dist/` (web kind ~27 KB) so a market's kwargs get about 2.5 KB
(title, description, outcomes, rules, URLs together). A larger market fails at the fee
estimate (`gen_call`) with `consume_message_fee: insufficient funds`, bucket
`submitted_messages`; nothing is sent.

### Write methods

| Method | Who | Returns | Notes |
|---|---|---|---|
| `create_oracle(kind: str, params: dict)` | anyone | `str` oracle address | Deploys `kind` with `params` as the constructor's keyword arguments and the **caller as `owner`** (`params` must not contain `owner`). The common parameters are validated here, so a bad market fails in this transaction. The child deploy is emitted with `on="finalized"`: it runs once this transaction is finalized. The address is the predicted ghost address (salt = registry size + 1) |
| `create_new_prediction_market(prediction_market_id, title, description, potential_outcomes, rules, data_source_domains, resolution_urls, earliest_resolution_date)` | anyone | `str` | v1-compatible. Same as `create_oracle("web", …)` with `resolve_policy="anyone"` (v1 let anyone resolve) |
| `add_kind(kind: str, code: str)` | factory owner | — | New kind. Name: `^[a-z][a-z0-9_]{0,31}$`. Code must carry a `"Depends"` header and define `IntelligentOracle` |
| `set_kind(kind: str, code: str)` | factory owner | — | Replace an existing kind's source |
| `transfer_ownership(new_owner: str)` | factory owner | — | |

### Views

| Method | Returns |
|---|---|
| `get_kinds()` | `list[str]`, in the order added |
| `get_kind_code(kind)` | `str` |
| `get_owner()` | `str` |
| `get_contract_addresses()` | `list[str]`, every oracle created, oldest first (v1 name kept) |
| `get_oracle_count()` | `int` |
| `get_oracle(index: int)` | `{address, kind, owner, prediction_market_id}` |

## Oracle: common to every kind

Every kind defines a contract class `IntelligentOracle` with the same base: storage,
policy, attempts, void, expiry and views. Only the evidence handling and the extra
constructor parameters differ.

### Common constructor parameters

Pass them by name (the factory always does). Defaults apply when omitted.

| Param | Type | Default | Rules |
|---|---|---|---|
| `prediction_market_id` | `str` | required | ≤ 200 chars. Your market id; not checked for uniqueness |
| `title`, `description` | `str` | required | ≤ 4000 chars each |
| `potential_outcomes` | `list[str]` | required | 2–64, unique (case-insensitive), non-empty. `UNDETERMINED` and `ERROR` are reserved |
| `rules` | `list[str]` | required | 1–50 non-empty rules, ≤ 4000 chars each |
| `resolution_date` | `str` | required | ISO date or datetime. A bare date means 00:00 UTC that day; a datetime without zone is UTC |
| `resolution_mode` | `str` | kind-specific | `not_before_date`: nobody can resolve before `resolution_date`. `event_before_deadline`: `resolution_date` is a deadline; the event can resolve the market before it |
| `no_event_outcome` | `str` | `""` | One of the outcomes: the answer when the event did not happen by the deadline. See each kind |
| `resolve_policy` | `str` | `"owner"` | `owner`, `allowlist`, `anyone`, `anyone_after_grace` (see below). Fixed at creation |
| `resolvers` | `list[str]` | `[]` | Addresses. Required for `allowlist`; also honoured by `anyone_after_grace` |
| `grace_seconds` | `int` | `0` | Required (> 0) for `anyone_after_grace` |
| `allow_admin_void` | `bool` | `false` | Lets the owner void the market (refund, never a winner) after an announced delay |
| `void_delay_seconds` | `int` | `0` | Required (> 0) when `allow_admin_void` |
| `refund_after_seconds` | `int` | `0` | 0 = off. Otherwise anyone may call `expire()` once `resolution_date + refund_after_seconds` has passed without a final outcome |
| `owner` | `str` | the deployer | Set by the factory to the `create_oracle` caller |

All seconds values are 0 … 10 years.

### Resolve policy

The owner can always resolve. Others, by policy:

| Policy | Who else may resolve |
|---|---|
| `owner` | nobody |
| `allowlist` | addresses in `resolvers` |
| `anyone` | everyone |
| `anyone_after_grace` | `resolvers` at any time; everyone from `resolution_date + grace_seconds` |

The policy never bypasses the time rule of `not_before_date`. `set_anchor`, `announce_void`,
`cancel_void` and `execute_void` are owner-only under every policy. `expire()` is open to
everyone.

### Write methods

| Method | Notes |
|---|---|
| `resolve_with_attempt(evidence_url: str, attempt_key: str)` | The method for keepers. One attempt per `attempt_key` (≤ 200 chars; `auto:` prefix reserved). If the key is already recorded: same `evidence_url` → no-op (safe to retry after a timeout); different `evidence_url` → reverts. A key is recorded only when an attempt completes (resolved, undetermined or error); a reverted attempt (e.g. `[TRANSIENT]`) leaves the key free |
| `resolve(evidence_url: str = "")` | Same with an automatic key `auto:<n>` (v1-compatible) |
| `announce_void(reason: str)` | Owner, only if `allow_admin_void`. Reason 1–500 chars. Starts the delay; one announcement at a time |
| `cancel_void()` | Owner. Withdraws the announcement |
| `execute_void()` | Owner, once `void_executable_at` has passed. Status → `Void`, outcome `UNDETERMINED`, `void_kind="admin"` |
| `expire()` | Anyone, when `refund_after_seconds > 0` and the refund window has passed. Status → `Void`, `void_kind="expired"` |

A resolution that lands while a void is announced wins: the oracle becomes final and the void
can no longer execute.

### Status and outcome

| `status` | Final | Meaning |
|---|---|---|
| `Active` | no | No final outcome. After an attempt, `outcome` is `UNDETERMINED` |
| `Error` | no | The last attempt's verdict was `ERROR` or an unlisted outcome. Resolving again is allowed |
| `Resolved` | yes | `outcome` is one of `potential_outcomes` |
| `Void` | yes | No winner: `outcome` is `UNDETERMINED`, `void_kind` is `admin` or `expired` |

### Outcome code (for EVM consumers)

`get_outcome_code() -> int`:

| Value | Meaning |
|---|---|
| `0` | pending: status `Active` or `Error` |
| `1 … N` | `Resolved`; index of the outcome in `potential_outcomes` plus one |
| `2**128 - 1` (`340282366920938463463374607431768211455`) | `Void`: final with no winner, refund |

It fits a `uint128` and is the value a bridge message should carry. `get_dict()["outcome_code"]`
holds the same value.

### Views

| Method | Returns |
|---|---|
| `get_status()` | `str` |
| `get_outcome()` | `str` (`""` before any attempt) |
| `get_outcome_code()` | `int` (above) |
| `get_attempt_count()` | `int` |
| `get_attempt(index: int)` | attempt dict (below) |
| `get_dict()` | everything (below) |

Attempt dict: `attempt_key`, `evidence_url` (what the caller passed), `source_url` (what the
verdict rests on), `outcome`, `status` (`resolved` / `undetermined` / `error`), `analysis`
(JSON string of the verdict), `evidence_text`, `recorded_at` (ISO, transaction time),
`caller`.

`get_dict()` keys, all kinds: `contract_version`, `kind`, `prediction_market_id`, `title`,
`description`, `potential_outcomes`, `rules`, `data_source_domains`, `resolution_urls`,
`resolution_date`, `earliest_resolution_date` (= `resolution_date`, v1 name), `resolution_mode`,
`no_event_outcome`, `owner`, `creator` (the deploying address: the factory when created
through it), `resolve_policy`, `resolvers`, `grace_seconds`, `allow_admin_void`,
`void_delay_seconds`, `refund_after_seconds`, `status`, `outcome`, `outcome_code`,
`analysis` (JSON string: `outcome`, `reasoning`, and per kind `relevant_sources`,
`evidence`, `held`), `source_url`, `evidence_text`, `resolved_at`, `void_kind`,
`void_reason`, `void_announced_at`, `void_executable_at`, `admin_log` (list of
`{action, reason, at, by}`), `attempt_count`, `attempts`. Plus the kind's own keys.

## Kind `web`

Resolves from web pages rendered as text (`gl.nondet.web.render`, 10 s wait). A page that renders empty is
downloaded with `gl.nondet.web.get`: if it is a PDF, its text is used. The reader
follows the file's own page tree and fails with `[EXTERNAL]` when any part cannot be read: a scanned page, invisible
text, a hidden layer, a filled form, a password, a damaged file, or one over the limits (10 MB, 400,000 characters,
1,000 pages). A single character it cannot map reads as U+FFFD. It does not detect text hidden by colour or position,
or text inside an image on a page that also has text.

Extra constructor parameters (positional order of the first eight matches v1):

| Param | Type | Default | Notes |
|---|---|---|---|
| `data_source_domains` | `list[str]` | `[]` | For `domain_evidence_url`. Normalized to the host without `www.`; subdomains are allowed |
| `resolution_urls` | `list[str]` | `[]` | For `fixed_urls`. 1–10 http(s) URLs |
| `evidence_mode` | `str` | inferred | `fixed_urls` or `domain_evidence_url`; inferred from which list is set. The lists are mutually exclusive |
| `resolution_mode` | `str` | `not_before_date` | `event_before_deadline` requires `no_event_outcome` |

- `fixed_urls`: call `resolve*` with `evidence_url=""`. Every listed page is read.
- `domain_evidence_url`: pass one http(s) page on an allowed domain per attempt.
- Each page gets its own consensus verdict. With more than one page a second consensus pass
  aggregates them. A page that fails with `[TRANSIENT]` or `[EXTERNAL]` is passed to the
  aggregation as unavailable; the attempt reverts only if every page fails.
- `event_before_deadline`: a verdict equal to `no_event_outcome` before the deadline is
  held as `UNDETERMINED` (analysis carries `held`), because the event may still happen.
  Other outcomes resolve immediately.

Extra `get_dict()` keys: `evidence_mode`, `data_source_domains`, `resolution_urls`.

## Kind `tweet_proxy`

Resolves from one post on X, read through an evidence proxy (an immutable public snapshot
service) because X pages do not render for validators.

| Param | Type | Default | Notes |
|---|---|---|---|
| `resolution_date` | `str` | required | positional 6 |
| `target_handle` | `str` | required | positional 7. 1–15 of `[A-Za-z0-9_]`; a leading `@` is dropped |
| `evidence_proxy_url` | `str` | required | positional 8. `https://` template with a `{url}` placeholder, replaced by the URL-encoded post permalink. Example: `https://proxy.example/api/post?url={url}` |
| `anchor_required` | `bool` | `true` | Resolve only after `set_anchor` |
| `no_event_sentinel` | `str` | `""` | Optional evidence value meaning "no qualifying post by the deadline". Must not be a URL. Requires `no_event_outcome` |
| `resolution_mode` | `str` | `event_before_deadline` | |

- `set_anchor(anchor_url: str)`: owner, once. Posts with an id at or below the anchor's cannot
  resolve the market.
- `evidence_url` is a post permalink `https://(www.|mobile.)?(x|twitter).com/<handle>/status/<id>`.
  Before any fetch the contract checks the permalink's handle (case-insensitive), that the post is newer
  than the anchor, and in `event_before_deadline` mode that the post was published before the
  deadline (from the id's embedded time).
- The proxy must answer HTTP 200 with the post text **and its author's handle**, as text or
  JSON (X's public oEmbed endpoint, `https://publish.x.com/oembed?url={url}`, has this
  shape). Any other status, or an empty body, reverts `[TRANSIENT]`: the model never judges
  an error page.
- The handle in the permalink proves nothing: X serves a post under any handle in its URL.
  A reply that does not name `target_handle` (whole word, case-insensitive) reverts
  `[EXTERNAL]` before the model is asked, and the model accepts only a post that the text
  shows was written by `target_handle`; a post that only mentions it is `UNDETERMINED`.
- Passing `no_event_sentinel` as `evidence_url` at or after the deadline resolves to
  `no_event_outcome` without fetching anything.

Extra `get_dict()` keys: `target_handle`, `evidence_proxy_url`, `anchor_required`,
`anchor_url`, `anchor_post_id`, `no_event_sentinel`.

## Calling from genlayer-js 2.x

```ts
import { createClient, createAccount } from "genlayer-js";
import { testnetBradbury } from "genlayer-js/chains";

const client = createClient({ chain: testnetBradbury, account: createAccount(privateKey) });

const params = new Map<string, any>([
  ["prediction_market_id", "m-42"],
  ["title", "Who wins the final?"],
  ["description", "Resolves on the official result page."],
  ["potential_outcomes", ["Team A", "Team B", "Draw"]],
  ["rules", ["The official final score decides; extra time counts."]],
  ["resolution_urls", ["https://example.org/final/result"]],
  ["resolution_date", "2027-07-20T22:00:00Z"],
  ["resolve_policy", "anyone_after_grace"],
  ["grace_seconds", 86400n],
  ["refund_after_seconds", 14n * 86400n],
]);

const hash = await client.writeContract({
  address: factoryAddress,
  functionName: "create_oracle",
  args: ["web", params],
  value: 0n,
  // On networks with a fee policy the create transaction must also fund the child deploy
  // message: estimate with client.estimateTransactionFeesForWrite(...) and pass `fees`.
});
```

The oracle address is the method's return value, and it is also in the registry
(`get_contract_addresses()`). Wait until the create transaction is finalized before
reading the oracle: the deploy runs only then.

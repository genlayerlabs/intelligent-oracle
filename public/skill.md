---
name: intelligent-oracle
description: Design, deploy, resolve and monitor a GenLayer Intelligent Oracle prediction market (v2) from any coding agent. Use when a user wants a market settled by public web evidence or by a post on X, without opening the web UI.
---

# Intelligent Oracle

An Intelligent Oracle is a GenLayer contract that settles a prediction market. GenLayer validators read public evidence and reach consensus on one of the market's outcomes. The user describes a market in natural language. You draft a market spec, check it, create the oracle through a public factory, and then trigger and watch its resolution.

This skill covers the v2 contracts (`contract_version` 2.0.0):

- 2 to 64 outcomes.
- Two kinds: `web` and `tweet_proxy`.
- Resolve policies, an on-chain attempt log, owner void and refund expiry.

## Workflow

1. **Design.** Turn the idea into a market spec (below). Follow the drafting rules: they prevent markets that cannot resolve.
2. **Check.** Validate the spec against `https://intelligentoracle.com/market-spec.schema.json` and the drafting rules. If you can run TypeScript, use the app's dependency-free lint, `lintMarketSpec` in `src/lib/lint/`. Fix every error and address the warnings that change settlement.
3. **Create.** Call `create_oracle(kind, params)` on the factory. The method **returns the oracle address**. You do not need to poll for a child transaction.
4. **Wait for deployment.** The oracle deploys once the create transaction is finalized. Until then, `get_dict()` on that address fails. Poll it every 10 s.
5. **Verify.** Compare `title`, `potential_outcomes` and `resolution_date` from `get_dict()` with what you submitted.
6. **Resolve and monitor.** Once the time rule allows it, call `resolve_with_attempt(evidence_url, attempt_key)`. Read the attempts and the status until it is final (`Resolved` or `Void`).

## Network and factory address

Fetch the current network pointers:

```
GET https://intelligentoracle.com/oracle-meta.json
```

```json
{
  "contractVersion": "2.0.0",
  "defaultNetwork": "testnetBradbury",
  "networks": {
    "studionet":       { "chainId": 61999, "rpcUrl": "https://studio.genlayer.com/api", "readRpcUrl": "https://studio.genlayer.com/api", "factoryAddress": "0x…", "sourceCheckAddress": null },
    "testnetBradbury": { "chainId": 4221, "rpcUrl": "https://rpc.testnet-chain.genlayer.com", "readRpcUrl": "https://rpc.bradbury.genlayer.com", "factoryAddress": "0x…", "sourceCheckAddress": "0x…" },
    "testnetClarke":   { "chainId": 4221, "rpcUrl": "https://rpc.testnet-chain.genlayer.com", "readRpcUrl": null, "factoryAddress": null, "sourceCheckAddress": null }
  },
  "legacy": { "factoryAddress": "0x…", "note": "v1 factory, not compatible" },
  "updatedAt": "YYYY-MM-DD"
}
```

- Always read the addresses from the live file; the values above are placeholders. Bradbury is the default network.
- When a network's `factoryAddress` is `null`, no public v2 factory exists there yet. Ask the user for one, or deploy your own (see the end of this skill).
- Never use `legacy.factoryAddress` with this skill.
- **Reads** (`gen_call`) go to the node RPC (`readRpcUrl`). The chain RPC does not serve `gen_call`. With genlayer-js, set `endpoint` to the read RPC.
- **Studio** is free, and an ephemeral key works there.
- **Testnets** need a funded key, and every write must carry fees (below).

## The market spec

```json
{
  "kind": "web",
  "title": "Market question",
  "description": "What will be resolved",
  "potentialOutcomes": ["Yes", "No"],
  "rules": ["Concrete winning bar", "If no listed source shows the result, the market stays undetermined."],
  "dataSourceDomains": ["example.com"],
  "resolutionURLs": [],
  "resolutionDate": "YYYY-MM-DD",
  "resolutionMode": "not_before_date",
  "noEventOutcome": "",
  "resolvePolicy": "anyone",
  "refundAfterSeconds": 1209600
}
```

### Common fields

| Field | Rules |
|---|---|
| `kind` | `web` (web pages) or `tweet_proxy` (one original post on X, read through an evidence proxy) |
| `potentialOutcomes` | 2 to 64, unique (case-insensitive). `UNDETERMINED` and `ERROR` are reserved. With more than two, add a catch-all such as `Other` |
| `rules` | 1 to 50, at most 4000 characters each |
| `resolutionDate` | ISO date (00:00 UTC) or datetime with zone |
| `resolutionMode` | `not_before_date`: nobody can resolve before the date (web default). `event_before_deadline`: the date is a deadline, and the event can settle the market earlier (tweet default) |
| `noEventOutcome` | The outcome when the event did not happen by the deadline. Required for web with `event_before_deadline`; recommended for tweets |
| `resolvePolicy` | `anyone` (recommended), `owner`, `allowlist` with `resolvers`, or `anyone_after_grace` with `resolvers` and `graceSeconds` > 0. The owner can always resolve |
| `allowAdminVoid`, `voidDelaySeconds` | The owner can announce a void (refund, never a winner) and execute it after the delay |
| `refundAfterSeconds` | Anyone can `expire()` an unresolved market this long after `resolutionDate`. `0` turns it off. The app default is 14 days |

### Web fields

- `dataSourceDomains` (up to 50, subdomains accepted) **or** `resolutionURLs` (1 to 10 fixed https pages), never both.

### Tweet fields

- `targetHandle` (`@name`, 1 to 15 of `[A-Za-z0-9_]`).
- `evidenceProxyUrl` (an `https://` template containing `{url}`).
- Optional `noEventSentinel`: a short token that is not a URL, and requires `noEventOutcome`.
- No web sources.

## Drafting rules

These are the rules the hosted assistant follows and the app's lint enforces. The full guide is at `https://github.com/genlayerlabs/intelligent-oracle/blob/main/docs/rule-writing-guide.md`.

**Avoid the silent refund**

- Map source outages, ambiguity and "cannot determine" to UNDETERMINED (a refund), never to an outcome. "Did not happen" is a real outcome; "we could not tell" is not.
- Add a rule that says what happens on failure.
- Keep a refund window or an owner void, so that an undeterminable market can close.

**Outcomes**

- They must cover every real result. Add `Other`, `None` or `Draw` when needed.
- Keep labels short and put the detail in the rules.

**Public verifiability**

- Only public pages that anyone can read without logging in.
- Reshape markets about private messages, inboxes or groups to the nearest public record, or decline them.

**Sources**

- Before you publish, open every source and confirm that the final answer appears as plain text without a login, paywall, cookie wall or bot check.
- Fixed URLs must be the deepest stable page that will show the result (a results table, a filing), never a homepage.
- With domains, name 3 to 5 strong primary sources; one excellent official source is also fine.
- Never use `x.com`, `twitter.com` or `t.co` as web sources. Use `tweet_proxy` instead.

**Posts**

- Only the account's original posts count. Replies, reposts, quote posts and "any activity" cannot be judged from one post.

**Timing**

- Pin relative events ("the next match") to a specific event.
- With `not_before_date`, set the date after the result will be published, usually the day after the event.
- Never use a date in the past.

**Drafting behavior**

- Draft on the first turn with sensible defaults. Ask at most one blocking question.
- Every draft is paired with one or two sentences naming what you drafted, so the user can change it.
- Never invent thresholds, entities or dates the user did not give.

## Source defaults (web)

Editorial defaults — use these unless the user names a specific source. For topics outside this list, pick the most authoritative public source and tell the user it isn't on the verified list so they can confirm or replace it.

- **Crypto prices** → `api.binance.com` (preferred: pair candles + spot). Fallbacks: `hermes.pyth.network` (latest spot), `benchmarks.pyth.network` (historical Pyth).
- **Weather** → `wunderground.com` (global default). US-specific: `weather.gov`. Hong Kong: `weather.gov.hk`.
- **Soccer** → `espn.com` for major leagues (Bundesliga, EPL, La Liga, Ligue 1/2, Argentine, Saudi, Peruvian, Bolivian, Colombian, Mexican, Scottish, Costa Rican, Czech, Turkish, Russian, Romanian, Norwegian, J-League) and international tournaments (World Cup, Euros, Copa America); `foxsports.com` for Italian Serie A/B and English Championship; `flashscore.com` for Brazilian Serie A/B; `uefa.com` for Champions League; `nwslsoccer.com` (NWSL), `mlssoccer.com` (MLS), `indiansuperleague.com` (Indian Super League).
- **Basketball** → `espn.com` (NBA + WNBA scoreboards).
- **Hockey** → `nhl.com` (NHL), `en.khl.ru` (KHL).
- **Esports** → `gol.gg` (League of Legends), `vlr.gg` (Valorant), `api.opendota.com` (Dota 2), `liquipedia.net` (CoD / SC2 / R6 / Overwatch and event-level coverage).
- **Combat sports** → `ufc.com` (UFC), `espn.com` (MMA fallback).
- **Golf** → `espn.com` (PGA leaderboard). Do **not** use `pgatour.com`.
- **App Store rankings** → `apps.apple.com` (iPhone charts at `/us/charts/iphone`).
- **Box office** → `the-numbers.com`.
- **Polymarket user activity** → `xtracker.polymarket.com`.
- **Earthquakes** → `earthquake.usgs.gov`.
- **Climate / temperature anomalies** → `data.giss.nasa.gov`.
- **US air-travel volume** → `tsa.gov`.
- **Maritime / port activity** → `portwatch.imf.org`.
- **Politics / elections** → prefer the national electoral authority; fall back to `apnews.com`.

The live verified catalog lives at `https://gym.genlayer.foundation/api/benchmarks/sources-bench/sources`. If it marks a host as `BLOCKED`, drop it. If it surfaces a `REROUTE` pair, swap to the alternative. If an editorial default above isn't listed at all, use it anyway — the catalog is a known-host registry, not an allowlist.

## Create (genlayer-js 2.x)

```ts
import { createAccount, createClient } from "genlayer-js";
import { studionet } from "genlayer-js/chains";   // or testnetBradbury

const client = createClient({
  chain: studionet,
  // Testnets: endpoint: "https://rpc.bradbury.genlayer.com" (node RPC for gen_call).
  account: createAccount(process.env.PRIVATE_KEY), // Studio: createAccount() is an ephemeral key
});

const params = new Map<string, unknown>([
  ["prediction_market_id", "my-market-1"],          // required, ≤ 200 chars
  ["title", spec.title],
  ["description", spec.description],
  ["potential_outcomes", spec.potentialOutcomes],
  ["rules", spec.rules],
  ["resolution_date", spec.resolutionDate],
  ["resolution_mode", spec.resolutionMode],
  ["no_event_outcome", spec.noEventOutcome ?? ""],
  ["resolve_policy", spec.resolvePolicy ?? "anyone"],   // the contract default is "owner"
  ["refund_after_seconds", BigInt(spec.refundAfterSeconds ?? 0)],
  // web: ["data_source_domains", [...]] OR ["resolution_urls", [...]]
  // tweet_proxy: ["target_handle", "name"], ["evidence_proxy_url", "https://…{url}"], ["no_event_sentinel", "…"]
  // optional: ["resolvers", [...]], ["grace_seconds", 86400n], ["allow_admin_void", true], ["void_delay_seconds", 86400n]
]);

const call = { address: FACTORY, functionName: "create_oracle", args: [spec.kind, params], value: 0n };
// Networks with a fee policy (testnets, and hosted Studio) need explicit fees. The estimate also
// funds the child deploy message (messageAllocations). It executes the call, so a bad spec fails here.
const est = await client.estimateTransactionFeesForWrite(call);
const hash = await client.writeContract({
  ...call,
  fees: { distribution: est.distribution, feeValue: est.feeValue, messageAllocations: est.messageAllocations },
});
const receipt = await client.waitForTransactionReceipt({ hash, waitUntil: "decided" });
// The return value is the oracle address: receipt.consensus_data.leader_receipt[0].result
// (Studio: {status: "return", payload: {readable: "\"0x…\""}}). Fallback: the registry,
// get_oracle_count() / get_oracle(i) → {address, kind, owner, prediction_market_id}.
```

Do not pass `owner`: the factory sets it to the caller.

The leader receipt's `execution_result` is `ERROR` when the call reverted. Its result text carries a tag:

| Tag | Meaning |
|---|---|
| `[EXPECTED]` | Wrong input or not allowed. Fix the call |
| `[TRANSIENT]` | Source or network trouble. Retry later |
| `[EXTERNAL]` | The source refused |
| `[LLM_ERROR]` | The model failed. Retry |

Log only the hash, the address and a few fields. Full receipts are large.

## Resolve

An oracle does not resolve itself. Once the time rule allows it, and your address is allowed by the policy, call:

```ts
await client.writeContract({
  address: oracle,
  functionName: "resolve_with_attempt",
  args: [evidenceUrl, attemptKey],   // attemptKey: your idempotency key, ≤ 200 chars, not "auto:…"
  value: 0n,
  fees,                              // estimate as above on fee-policy networks
});
```

- **Web, fixed URLs:** `evidenceUrl = ""`. Every listed page is read.
- **Web, domains:** one https page on an allowed domain (subdomains count). Prefer the deepest page that shows the result.
- **Tweet:** the post permalink `https://x.com/<handle>/status/<id>`. The owner must call `set_anchor(url)` first when `anchor_required`. Only posts newer than the anchor count. At or after the deadline, the `no_event_sentinel` resolves to `no_event_outcome`.
- **Retrying the same key:**
  - With the same URL, the call is a no-op, so it is safe to retry after a timeout.
  - With a different URL, the call reverts.
  - A key is recorded only when an attempt completes. A `[TRANSIENT]` revert leaves the key free.
- In `event_before_deadline` mode, a "no event" verdict before the deadline is held as UNDETERMINED (`held` in the analysis), because the event may still happen.

`resolve(evidence_url="")` also exists, with an automatic key.

## Monitor

```ts
const state = await client.readContract({ address: oracle, functionName: "get_dict", args: [] });
const count = await client.readContract({ address: oracle, functionName: "get_attempt_count", args: [] });
const last = await client.readContract({ address: oracle, functionName: "get_attempt", args: [count - 1n] });
```

| `status` | Final | Meaning |
|---|---|---|
| `Active` | no | No final outcome yet. After an attempt, `outcome` is `UNDETERMINED`. Try again with better evidence |
| `Error` | no | The last verdict was `ERROR` or an unlisted outcome. **Retryable** |
| `Resolved` | yes | `outcome` is one of `potential_outcomes` |
| `Void` | yes | No winner, refund. `void_kind` is `admin` (owner void) or `expired` (refund window) |

- **Attempt fields:** `attempt_key`, `evidence_url`, `source_url`, `outcome`, `status` (`resolved` / `undetermined` / `error`), `analysis` (a JSON string with `outcome`, `reasoning`, `relevant_sources`, `evidence`, `held`), `evidence_text`, `recorded_at`, `caller`.
- **`get_outcome_code()`** returns:
  - `0`: pending.
  - `1…N`: the index of the resolved outcome plus one.
  - `2**128 - 1`: void.
- **Void and expiry:**
  - `announce_void(reason)` → wait `void_delay_seconds` → `execute_void()`. Owner only, and only with `allow_admin_void`. A resolution that lands first wins.
  - `expire()`: anyone can call it once `resolution_date + refund_after_seconds` has passed without a final outcome.
- **Listing:**
  - `get_contract_addresses()` returns every oracle, oldest first.
  - `get_oracle(i)` returns kind, owner and market id.
- **Polling:** poll every 15 s or slower, and stop once the market is final.

## Source check (optional, advisory)

When `sourceCheckAddress` is set for the network:

- `get_verdict(url, claim)` is a free read. It returns `{found, status, why, checked_at}`, where `status` is one of `usable`, `readable_irrelevant`, `paywall`, `login`, `consent`, `bot_check`, `empty` or `error`.
- `check(url, claim)` is a write that asks validators to read the page now.
- The verdict is advisory and never blocks creation.

## Troubleshooting

- **`[EXPECTED]` on create:** the spec breaks a contract rule. Common causes:
  - Both source lists are set.
  - A reserved or duplicate outcome.
  - `allowlist` without resolvers.
  - `anyone_after_grace` without `graceSeconds`.
  - `allow_admin_void` without a delay.
  - `event_before_deadline` without `no_event_outcome`.
- **`fees are required on this chain`:** estimate with `estimateTransactionFeesForWrite` and pass `fees`.
- **`Contract … not found` right after create:** the oracle deploys only once the create transaction is finalized. Keep polling.
- **`[EXPECTED]` on resolve:** too early (time rule), a caller not allowed by the policy, an evidence URL off the allowed domains, a tweet without its anchor, or a key reused with another URL.
- **`[TRANSIENT]`:** no source could be read. The key stays free, so retry later or with another page.
- **Status `Active` after an attempt:** the panel returned UNDETERMINED. Retry with a page that shows the result.

## Run your own factory

```bash
cd scripts && npm install && NETWORK=studionet npm run deploy   # ephemeral key on Studio
```

This deploys a fresh factory, adds the `web` and `tweet_proxy` kinds, and writes the address to `.env.local`.

## Canonical version

This skill is published at `https://intelligentoracle.com/skill.md`. Refetch it if you suspect it is stale.

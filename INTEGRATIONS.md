# Integrations

How this repo talks to the outside world. Internal structure is not in scope (see ARCHITECTURE.md if present); which systems exist and who owns what data is cluster-level (see the parent CLAUDE.md).

Three deployables share this repo: the **web app** (Next.js, `src/`), the **deploy script** (`scripts/deploy.ts`, own `package.json`) and the **contracts** (`intelligent-contracts/`, run on GenVM, not in the app process).

## Outbound — we call them

### GenLayer node RPC, reads (GenLayer network, per network)
- **App**: web app
- **Direction**: read
- **Transport**: JSON-RPC
- **Auth**: none
- **Endpoint**: per network, resolved in `getNetworkConfig`. Studio / localnet: same URL as the chain RPC (`NEXT_PUBLIC_GENLAYER_RPC_URL` / `NEXT_PUBLIC_LOCALNET_RPC_URL` override, else the `genlayer-js/chains` default). Bradbury: `NEXT_PUBLIC_BRADBURY_READ_RPC_URL`, else `NEXT_PUBLIC_GENLAYER_READ_RPC_URL` (legacy target network only, see below), else `https://rpc.bradbury.genlayer.com`. Clarke: `NEXT_PUBLIC_CLARKE_READ_RPC_URL` (no built-in default). Studio/localnet are called directly from the browser; Bradbury/Clarke go through the same-origin proxy `/api/genlayer-rpc/<network>` (node RPCs send no CORS headers)
- **Cadence**: per page view / per action; explorer refresh reads at most 4 oracles in parallel and skips cached final (Resolved/Void) oracles; reads retry with exponential backoff on HTTP 429 / rate limit (hosted Studio allows ~30 requests/min per client); a legacy-alias factory gets one `get_oracle_count` probe per session; receipt polling every 3 s, up to 200 retries (~10 min) per write
- **We consume**: `gen_call` reads (`get_dict`, `get_attempt_count`, `get_attempt`, factory `get_contract_addresses` / `get_oracle_count` / `get_oracle`, SourceCheck `get_verdict`), fee estimates, transaction receipts (`waitUntil: "decided"`)
- **Degrades**: no read URL for the network → UI shows "No GenLayer node RPC is configured for <network> reads." and every read/write throws; RPC errors surface as the hook's `lastError`; a failed explorer refresh keeps the cached rows (rows never read show `Unavailable`, not `Deploying`)
- **Code**: `src/lib/genlayer-config.ts:285 (getNetworkConfig)`, `src/lib/genlayer-config.ts:337 (getBrowserReadEndpoint)`, `src/lib/use-genlayer.ts:151 (readClient)`, `src/lib/use-genlayer.ts:324 (refreshOracles)`, `src/lib/rpc-throttle.ts:33 (withRetry)`, `src/lib/factory-check.ts:39 (checkV2Factory)`

### GenLayer chain RPC, writes via the user's wallet (GenLayer network, per network)
- **App**: web app
- **Direction**: write
- **Transport**: on-chain tx
- **Auth**: user's wallet signature (EIP-1193 provider from Privy/wagmi); no server key
- **Endpoint**: `network.writeRpcUrl` — `genlayer-js/chains` default per network; `NEXT_PUBLIC_LOCALNET_RPC_URL` for localnet; `NEXT_PUBLIC_GENLAYER_RPC_URL` overrides the legacy target network (`NEXT_PUBLIC_GENLAYER_NETWORK`, or `studionet` when unset) and is ignored when its host is a known RPC of another network. The wallet is asked to add/switch to that chain
- **Cadence**: per user action (create oracle, resolve, void lifecycle, SourceCheck)
- **We consume**: tx hash; outcome read back through the read RPC
- **Degrades**: localhost RPC on a public origin → hard error telling the deployer to set `NEXT_PUBLIC_GENLAYER_RPC_URL`; wallet cannot reach RPC → re-adds the chain once, then errors; fee estimation "method not found" → sends without fees; node cannot simulate the call ("Internal error", the public Bradbury node on web/LLM writes) or its own web request failed (e.g. `SENDING_REQUEST` to publish.x.com) → the fee policy's default budget; any other simulated revert on a testnet (no reason given) → readable error, nothing sent; `create_oracle` estimate without a message allocation (Bradbury's `gen_call` reports no fee accounting) → adds a deploy-message allocation (~2 GEN budget, unused part refunded); simulated revert → surfaced as the contract's tagged message; LEADER_TIMEOUT / VALIDATORS_TIMEOUT → keeps waiting up to 10 min while the round rotates; testnet receipt `txExecutionResultName` other than `FINISHED_WITH_RETURN` → error with the tagged revert decoded from `eqBlocksOutputs`
- **Code**: `src/lib/use-genlayer.ts:236 (getWriteClient)`, `src/lib/use-genlayer.ts:257 (sendWrite)`, `src/lib/use-genlayer.ts:118 (feesFor)`, `src/lib/write-fees.ts:67 (estimateWriteFees)`, `src/lib/write-fees.ts:117 (waitForDecision)`, `src/lib/write-fees.ts:150 (failedExecution)`, `src/lib/wallet-rpc.ts:122 (assertPublicRpcConfiguration)`, `src/lib/wallet-rpc.ts:128 (assertWalletRpcReachable)`

### GenLayer node RPC, server-side proxy upstream
- **App**: web app (route `/api/genlayer-rpc/[network]`)
- **Direction**: read
- **Transport**: JSON-RPC
- **Auth**: none; sends `user-agent: intelligent-oracle-app`
- **Endpoint**: `config.readRpcUrl` for the requested network (see the read entry above)
- **Cadence**: per proxied browser request
- **We consume**: the upstream JSON-RPC response, passed through with its status and content type
- **Degrades**: no read URL → JSON-RPC error -32000, HTTP 503; upstream unreachable or >30 s → -32603, HTTP 502
- **Code**: `src/app/api/genlayer-rpc/[network]/route.ts:44`

### OpenRouter (vendor) — assistant LLM
- **App**: web app (route `/api/chat`)
- **Direction**: read/write
- **Transport**: HTTP REST (via `@openrouter/ai-sdk-provider`, streamed)
- **Auth**: `OPENROUTER_API_KEY` (Bearer, set by the SDK)
- **Endpoint**: `${OPENROUTER_BASE_URL}` (default `https://openrouter.ai/api/v1`), model `${OPENROUTER_MODEL}` (default `openai/gpt-5-mini`)
- **Cadence**: per `/api/chat` request; `maxDuration` 30 s, max 2400 output tokens, one forced tool `proposeOracleConfig`
- **We consume**: a streamed market-spec proposal (tool call), checked by the deterministic lint
- **Degrades**: key unset → HTTP 500 `OPENROUTER_API_KEY is not configured.`; stream error → generic "The assistant could not complete this response."
- **Code**: `src/app/api/chat/route.ts:41 (POST)`, `src/app/api/chat/route.ts:61 (createOpenRouter)`

### GenLayer Gym sources catalogue (`gym.genlayer.foundation`)
- **App**: web app (`/api/chat`) and the `sync-sources` tool
- **Direction**: read
- **Transport**: HTTP REST
- **Auth**: none
- **Endpoint**: `https://gym.genlayer.foundation/api/benchmarks/sources-bench/sources` (hard-coded)
- **Cadence**: live per `/api/chat` request, cached 1 h (`next.revalidate`), 4 s timeout; snapshot regenerated manually with `npm run sync-sources`
- **We consume**: host → `direct` | `alt` | `blocked` reachability verdicts, fed into the assistant prompt and the draft lint
- **Degrades**: any failure → build-time snapshot `FALLBACK_SOURCES_CATALOG`; the prompt says it is a snapshot. The wizard's client-side lint always uses the snapshot
- **Code**: `src/lib/sources-catalog.ts:40 (fetchSourcesCatalog)`, `src/lib/sources-catalog.generated.ts:8`, `src/components/wizard/wizard-page.tsx:219`, `tools/sync-sources-catalog.ts:31`

### Privy (vendor) — wallet connection
- **App**: web app (browser)
- **Direction**: read/write
- **Transport**: unknown (Privy SDK, `@privy-io/react-auth` + `@privy-io/wagmi`)
- **Auth**: `NEXT_PUBLIC_PRIVY_APP_ID`, optional `NEXT_PUBLIC_PRIVY_CLIENT_ID` (public identifiers)
- **Endpoint**: Privy SDK defaults (not configured in this repo)
- **Cadence**: on wallet connect
- **We consume**: an external wallet (MetaMask, Rainbow, injected, WalletConnect QR); embedded wallets off, `loginMethods: ["wallet"]`
- **Degrades**: app id unset → read-only mode (plain wagmi, no wallet); signing buttons alert that `NEXT_PUBLIC_PRIVY_APP_ID` is missing
- **Code**: `src/components/web3-provider.tsx:53`, `src/components/web3-provider.tsx:65 (PrivyProvider)`, `src/lib/use-privy-wallet.ts:17`

### Market sources and evidence pages (arbitrary web, fetched by validators)
- **App**: contracts (GenVM, not the web app)
- **Direction**: read
- **Transport**: HTTP REST via GenVM `gl.nondet.web.render` / `gl.nondet.web.get`
- **Auth**: none
- **Endpoint**: `web` kind: each oracle's `resolution_urls` / evidence URL, rendered as text (wait 10 s). `tweet_proxy` kind: the oracle's `evidence_proxy_url` template with `{url}` replaced by the URL-encoded post permalink. The reply must be HTTP 200 and name the author's handle; X's public oEmbed endpoint `https://publish.x.com/oembed?url={url}` has that shape (verified live on Bradbury, `docs/verification.md`). The app suggests a default template from `EVIDENCE_PROXY_URL_TEMPLATE` (assistant prompt only; never fetched by the app)
- **Cadence**: per `resolve_with_attempt` transaction, by every validator
- **We consume**: page text / proxy response, judged by the validator LLM
- **Degrades**: `web`: an unreadable page is passed to aggregation as unavailable; every page failing reverts `[EXTERNAL]`/`[TRANSIENT]`. `tweet_proxy`: network failure, non-200 or empty reply reverts `[TRANSIENT]`; a reply that does not name the target handle reverts `[EXTERNAL]`. A reverted attempt records nothing and its key stays free (see `intelligent-contracts/VERDICTS_AND_ERRORS.md`)
- **Code**: `intelligent-contracts/src/kinds/web.py:189`, `intelligent-contracts/src/kinds/tweet_proxy.py:180`, `src/app/api/chat/route.ts:71`

### GenLayer RPC, deploy script
- **App**: deploy script
- **Direction**: read/write
- **Transport**: JSON-RPC, on-chain tx
- **Auth**: `PRIVATE_KEY` (signs locally; optional on Studio, where an ephemeral key is generated)
- **Endpoint**: writes `${RPC_URL}` or the `genlayer-js/chains` default for `${NETWORK}`; reads `${GENLAYER_RPC}`, else `https://rpc.bradbury.genlayer.com` on Bradbury, else `RPC_URL`
- **Cadence**: manual (`npm run deploy`, `npm run load-check` in `scripts/`)
- **We consume**: receipts; writes the new factory to the network's `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS` in the root `.env.local`
- **Degrades**: missing key off Studio → exits; failed receipt → exits with the execution result
- **Code**: `scripts/deploy.ts:58`, `scripts/deploy.ts:77 (rpc)`, `scripts/deploy.ts:175 (deploy)`

## Inbound — they call us

### Browser (this app) and allowed embedders — `/api/chat`
- **Transport**: HTTP REST, AI SDK UI message stream
- **Auth**: none; cross-origin only for origins in `ALLOWED_ORIGINS` (comma-separated; unset = same-origin only)
- **Endpoint we expose**: `POST /api/chat` (body `{ messages }`), `OPTIONS /api/chat`
- **They consume**: streamed assistant replies with a validated market spec
- **Code**: `src/app/api/chat/route.ts:18 (getCorsHeaders)`, `src/app/api/chat/route.ts:41`; caller `src/components/wizard/wizard-page.tsx:554`

### Browser (this app) — `/api/genlayer-rpc/[network]`
- **Transport**: JSON-RPC (single or batch)
- **Auth**: none; no CORS headers (same-origin use only)
- **Endpoint we expose**: `POST /api/genlayer-rpc/{studionet|localnet|testnetBradbury|testnetClarke}`. Read-only allowlist: `gen_call`, `gen_getContractSchema`, `gen_getContractSchemaForCode`, `gen_getContractCode`, `gen_getTransactionStatus`, `gen_getTransactionReceipt`, `gen_dbg_ping`, plus `eth_*` / `net_*` / `web3_*` except `eth_send*`, `eth_sign*`; `personal_`, `admin_`, `debug_`, `miner_`, `sim_`, `txpool_`, `wallet_` refused (403). Body max 512 KB (413); unknown network 404
- **They consume**: node RPC responses for Bradbury/Clarke reads (the browser calls Studio directly)
- **Code**: `src/app/api/genlayer-rpc/[network]/route.ts:17`, `src/lib/rpc-proxy.ts:15 (isAllowedProxyMethod)`

## On-chain

- **Networks**: `studionet`, `localnet`, `testnetBradbury`, `testnetClarke` (ids and chain RPCs from `genlayer-js/chains`); default by `NEXT_PUBLIC_GENLAYER_NETWORK`, else `defaultNetwork` in `public/oracle-meta.json` (`testnetBradbury`); the user can switch. Bradbury and Clarke share one wallet chain id
- **Contracts**: `IntelligentOracleFactory` (v2; `create_oracle(kind, params)`, kinds `web` and `tweet_proxy`), the per-market oracles it creates (`resolve_with_attempt`, `announce_void`, `cancel_void`, `execute_void`, `expire`, `set_anchor`, `get_dict`, `get_outcome_code`, `get_attempt*`), and an optional advisory **SourceCheck** contract (`check(url, claim)`, `get_verdict(url, claim)`). SourceCheck source is not in this repo
- **Address source of truth**: per network, in order: `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS`; then `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS` (legacy alias `NEXT_PUBLIC_IC_REGISTRY_ADDRESS`) for the legacy target network, used only if it answers `get_oracle_count` (a v2-only view; a v1 factory is ignored with a console warning); then `public/oracle-meta.json` (bundled at build time). SourceCheck: `NEXT_PUBLIC_*_SOURCE_CHECK_ADDRESS`, else `oracle-meta.json`. Oracle addresses come from the factory at runtime and are cached in browser storage
- **Signing**: the app never holds a key (user wallet); the deploy script signs with `PRIVATE_KEY`
- **SDK**: `genlayer-js` (app `^2.2.0`, script `2.2.0`), `viem`, `wagmi`
- **Code**: `src/lib/genlayer-config.ts:241 (resolveFactory)`, `src/lib/factory-check.ts:74 (resolveEffectiveFactory)`, `src/lib/use-genlayer.ts:393 (create_oracle)`, `src/lib/use-genlayer.ts:447 (resolveOracle)`, `src/lib/use-genlayer.ts:456 (callOracle)`, `src/lib/use-genlayer.ts:462 (readSourceVerdict)`, `intelligent-contracts/src/common/oracle_base.py:170`

## Environment variables

| Var | Used for | Required | Default |
|---|---|---|---|
| `OPENROUTER_API_KEY` | `/api/chat` LLM | yes for the assistant (500 without) | — |
| `OPENROUTER_MODEL` | assistant model | no | `openai/gpt-5-mini` |
| `OPENROUTER_BASE_URL` | OpenRouter base URL | no | `https://openrouter.ai/api/v1` |
| `ALLOWED_ORIGINS` | CORS allowlist for `/api/chat` | no | none (same-origin only) |
| `EVIDENCE_PROXY_URL_TEMPLATE` | default `tweet_proxy` evidence template suggested by the assistant | no | none (user fills it in) |
| `NEXT_PUBLIC_GENLAYER_NETWORK` | default network; also the target of the legacy un-prefixed vars | no | `oracle-meta.json` `defaultNetwork` (`testnetBradbury`) |
| `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS` | legacy alias: factory for `NEXT_PUBLIC_GENLAYER_NETWORK` (or `studionet` when unset); ignored unless it is a v2 factory | no | `oracle-meta.json` |
| `NEXT_PUBLIC_IC_REGISTRY_ADDRESS` | legacy alias of the above | no | — |
| `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS` | factory per network | no | `oracle-meta.json`, else the network shows a config error |
| `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_SOURCE_CHECK_ADDRESS` | SourceCheck per network | no | `oracle-meta.json`, else the source badge is hidden |
| `NEXT_PUBLIC_GENLAYER_RPC_URL` | legacy chain RPC override for `NEXT_PUBLIC_GENLAYER_NETWORK` (or `studionet` when unset); ignored if its host serves another network | no | `genlayer-js/chains` |
| `NEXT_PUBLIC_GENLAYER_READ_RPC_URL` | legacy node RPC override, same target rule, non-Studio networks | no | — |
| `NEXT_PUBLIC_BRADBURY_READ_RPC_URL` | Bradbury node RPC | no | `https://rpc.bradbury.genlayer.com` |
| `NEXT_PUBLIC_CLARKE_READ_RPC_URL` | Clarke node RPC | yes to read Clarke | — |
| `NEXT_PUBLIC_LOCALNET_RPC_URL` | localnet RPC | no | `genlayer-js/chains` |
| `NEXT_PUBLIC_PRIVY_APP_ID` | wallet connection | no (read-only without) | — |
| `NEXT_PUBLIC_PRIVY_CLIENT_ID` | Privy app client | no | — |
| `NEXT_PUBLIC_SITE_URL` | absolute links in the agent quickstart | no | `https://intelligentoracle.com` — **not in `.env.example`** (`src/components/marketing/agent-quickstart-tabs.tsx:16`) |
| `NETWORK`, `RPC_URL`, `GENLAYER_RPC`, `PRIVATE_KEY` | deploy script only | `PRIVATE_KEY` off Studio | `studionet` / chain default / see above / ephemeral on Studio |

## Not integrated

- No database, cache or queue: oracle lists live on-chain and in browser `localStorage`.
- No server-side signing key in the web app; every write is signed by the user's wallet. The RPC proxy refuses send/sign methods.
- No direct call to X/Twitter: tweet markets read posts only through the configured evidence proxy, from validators.
- No analytics, email or webhooks out. No scheduled jobs (`vercel.json` has no crons; CI only lints and tests contracts).
- The web app never fetches market source pages itself; only validators do.

<!-- scanned: 2026-12-04 -->

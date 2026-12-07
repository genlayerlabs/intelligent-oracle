# Intelligent Oracle

A reference Next.js app for creating, deploying, and monitoring AI-powered prediction-market oracles on GenLayer. Draft a market in plain English (2 to 64 outcomes), sign the create transaction from your own wallet, and let validator consensus resolve it against live web evidence or a post on X. It runs on GenLayer Studio and the Bradbury and Clarke testnets.

## What changed from the previous architecture

This repo previously shipped four moving parts behind a `docker-compose`: a Nuxt `bridge/` API, a Nuxt `ui-wizard/`, a Vite+Vue `explorer/`, and the GenLayer Python contracts. Everything UI- and runtime-related has been consolidated into a single Next.js 16 App Router app under `src/`:

- `bridge/` → `src/app/api/chat/route.ts` (Vercel AI SDK + OpenRouter, server-only key).
- `ui-wizard/` → `src/app/assistant` (AI-driven oracle drafting + live Market Draft panel).
- `explorer/` → `src/app/explorer` and `src/app/oracle/[address]`.
- `docker-compose.yml` → removed. Hosted GenLayer Studio (`https://studio.genlayer.com/api`) is the default; localnet is one env var away.
- Server-side bridge signer key → removed. Create and resolve transactions are signed by the user's connected wallet.

The contracts are now **Intelligent Oracle v2** (GenVM v0.6, Bradbury Phase 3 and Clarke): see [`intelligent-contracts/README.md`](intelligent-contracts/README.md) and [`intelligent-contracts/CONTRACT_API.md`](intelligent-contracts/CONTRACT_API.md). The app targets the v2 ABI (`create_oracle`, `resolve_with_attempt`, the on-chain attempt log, void and expiry).

Market drafting rules (silent refund, outcome coverage, public verifiability, source depth) are in [`docs/rule-writing-guide.md`](docs/rule-writing-guide.md) and are enforced by the deterministic lint in `src/lib/lint/`, which the wizard, the assistant and agents share. The market spec schema is [`docs/market-spec.schema.json`](docs/market-spec.schema.json), with samples in `docs/samples/`.

## Prerequisites

1. Node.js 20.9+ and npm 10+
2. Python 3.12+ for contract tests
3. GenLayer CLI:
   ```bash
   npm install -g genlayer
   genlayer network set studionet
   ```

The hosted Studio network (`https://studio.genlayer.com/api`) is the default. For local development with a validator network, run `genlayer init` and point the GenLayer RPC env var at `http://localhost:4000/api`.

## Quickstart

```bash
npm install
cp .env.example .env
npm run dev
```

## Project Structure

- `src/app` — Next.js App Router UI and route handlers:
  - `/` — landing page
  - `/assistant` — AI-driven oracle drafting wizard
  - `/explorer` — registry of deployed oracles
  - `/oracle/[address]` — oracle detail, attempt log, resolution, void and expiry
  - `/docs` — get-started guide
  - `/api/chat` — OpenRouter-backed streaming chat
  - `/api/genlayer-rpc/[network]` — read-only proxy to the network's node RPC (`gen_call`; the testnet node RPC has no CORS)
- `src/components` — React UI for landing, docs, wizard, and explorer
- `src/lib` — shared validation, the market lint (`src/lib/lint`), AI message parsing, GenLayer client hooks, and display helpers
- `intelligent-contracts/` — GenLayer Python contracts: `src/` modules, built into deployable `dist/` files by `build.py`
- `scripts/` — separate npm package for factory deployment, kept outside root app commands
- `tests/direct/` — Python direct-mode contract tests (genlayer-test)

## Environment

Copy `.env.example` to `.env` and fill in:

```bash
# Server-only
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=openai/gpt-5-mini
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Optional default evidence proxy for "post on X" markets
EVIDENCE_PROXY_URL_TEMPLATE=https://proxy.example/api/post?url={url}

# Bundled into the browser build
NEXT_PUBLIC_PRIVY_APP_ID=...
# Optional
NEXT_PUBLIC_GENLAYER_NETWORK=testnetBradbury  # studionet | testnetBradbury | testnetClarke | localnet; default from oracle-meta.json
NEXT_PUBLIC_PRIVY_CLIENT_ID=...
NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS=0x...       # your own factory; default from oracle-meta.json
NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_SOURCE_CHECK_ADDRESS=0x...  # advisory source check; default from oracle-meta.json
NEXT_PUBLIC_BRADBURY_READ_RPC_URL=https://rpc.bradbury.genlayer.com          # default
NEXT_PUBLIC_CLARKE_READ_RPC_URL=...                                          # none published yet
NEXT_PUBLIC_LOCALNET_RPC_URL=http://localhost:4000/api
# Legacy single-network variables: they apply to NEXT_PUBLIC_GENLAYER_NETWORK, or to studionet when it is unset
NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS=0x... # used only if it is a v2 factory (alias: NEXT_PUBLIC_IC_REGISTRY_ADDRESS)
NEXT_PUBLIC_GENLAYER_RPC_URL=...         # write RPC override; ignored if the host serves another network
NEXT_PUBLIC_GENLAYER_READ_RPC_URL=...    # read RPC override, same rule
```

`OPENROUTER_*` and `EVIDENCE_PROXY_URL_TEMPLATE` are server-only. Writes are signed by the connected wallet against the chain RPC and carry estimated fees on fee-policy networks. Reads (`gen_call`) go to the node RPC: directly on Studio, through `/api/genlayer-rpc/<network>` on testnets. The header's network switch shows networks that have a factory configured. Without `NEXT_PUBLIC_PRIVY_APP_ID` the app runs read-only. Public network pointers for agents are in `public/oracle-meta.json` (per network; `null` until a v2 factory is published). The app bundles the same file: with no GenLayer env at all it opens on Bradbury and uses the published factories and SourceCheck.

## Verification

```bash
npm run check
```

`npm run check` runs lint, TypeScript, unit tests, and the production Next.js build.

Individual checks:

```bash
npm run lint
npm run typecheck
npm run test
npm run build
```

Contract tests (Python):

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r tests/requirements.txt
python -m pytest -c tests/pytest.ini tests/direct
```

Contract linting:

```bash
python3 intelligent-contracts/build.py --check
python -m pip install "genvm-linter==0.11.1rc2"
export GENVM_REPO=genlayerlabs/genvm-manager GENVM_VERSION=v0.6.0-rc17
for c in intelligent-contracts/dist/*.py; do genvm-lint check "$c"; done
```

## Factory Deployment

The factory deploy script is a separate npm package and is user-invoked only.

```bash
cd scripts
npm install
cp .env.example .env
NETWORK=studionet npm run deploy
```

The script deploys an empty `IntelligentOracleFactory`, adds the `web` and `tweet_proxy` kinds, and writes the factory address to the root `.env.local` as `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS`. On Studio it uses an ephemeral key when `PRIVATE_KEY` is unset; testnets need a funded key.

## Branding / Forking

Repo URL, owner name, and optional Discord invite are centralized in `src/lib/site-meta.ts`. Fork-and-deploy users should edit that one file to point at their own repo and branding.

## Tech Stack

- Next.js 16 App Router, React 19, TypeScript
- Tailwind CSS v4
- Vercel AI SDK v6 with `@ai-sdk/react` and `@openrouter/ai-sdk-provider`
- `genlayer-js` 2.x (studionet, localnet, testnetBradbury, testnetClarke)
- GenVM Python intelligent contracts
- Observability: Vercel Web Analytics + Speed Insights (mounted in `src/app/layout.tsx`)

## License

The source code in this repository is MIT licensed — see [`LICENSE`](./LICENSE).

The MIT License does not grant rights to GenLayer trademarks, logos, product names, screenshots, brand assets, or marketing copy. Forks and downstream deployments should remove or replace GenLayer branding/content before public use. See [`NOTICE`](./NOTICE).

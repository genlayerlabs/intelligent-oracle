# AGENTS.md

Guidance for Codex agents working in this repository.

## Project Shape

This repo is a single root Next.js App Router application for creating and monitoring GenLayer intelligent oracles.

- `src/app` contains pages and route handlers:
  - `/`
  - `/assistant`
  - `/explorer`
  - `/oracle/[address]`
  - `/docs`
  - `/api/chat`
- `src/components` contains React UI components for the public landing/docs pages, wizard, and explorer.
- `src/lib` contains shared validation, AI message parsing, GenLayer client hooks, the market lint (`src/lib/lint`), and display helpers.
- `intelligent-contracts/` contains the Intelligent Oracle v2 contracts: edit `src/`, then run `build.py` to regenerate the committed `dist/` files. ABI: `intelligent-contracts/CONTRACT_API.md`.
- `scripts/` is a separate npm package for factory deployment. Keep it separate from root app commands unless the user explicitly wants to deploy.
- `tests/direct/` contains Python direct-mode contract tests (genlayer-test, GenVM v0.6.0-rc17).

The old `bridge`, `explorer`, and `ui-wizard` app folders were intentionally removed during the Next.js migration. Do not recreate them.

## Commands

Root UI/API verification:

```bash
npm run check
```

Individual root checks:

```bash
npm run lint
npm run typecheck
npm run test
npm run build
```

Python contract tests:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r tests/requirements.txt
python -m pytest -c tests/pytest.ini tests/direct
```

GenVM lint:

```bash
python3 intelligent-contracts/build.py --check
python -m pip install "genvm-linter==0.11.1rc2"
export GENVM_REPO=genlayerlabs/genvm-manager GENVM_VERSION=v0.6.0-rc17
for c in intelligent-contracts/dist/*.py; do genvm-lint check "$c"; done
```

Factory deployment is user-invoked only:

```bash
cd scripts && npm install && cp .env.example .env && npm run deploy
```

## Environment

Server-only env vars:

- `OPENROUTER_API_KEY`
- `OPENROUTER_MODEL`
- `OPENROUTER_BASE_URL`

None for GenLayer app writes. Users sign create and resolution transactions from their connected wallet.

Browser env vars:

All GenLayer variables are optional: `public/oracle-meta.json` is bundled at build time and supplies the default network and the published factory / SourceCheck per network.

- `NEXT_PUBLIC_GENLAYER_NETWORK` (`studionet`, `testnetBradbury`, `testnetClarke`, `localnet`; default from `oracle-meta.json`: `testnetBradbury`)
- `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS` and `..._SOURCE_CHECK_ADDRESS` (optional, per network)
- `NEXT_PUBLIC_{BRADBURY,CLARKE}_READ_RPC_URL`, `NEXT_PUBLIC_LOCALNET_RPC_URL` (optional overrides)
- Legacy: `NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS` (alias `NEXT_PUBLIC_IC_REGISTRY_ADDRESS`), `NEXT_PUBLIC_GENLAYER_RPC_URL`, `NEXT_PUBLIC_GENLAYER_READ_RPC_URL`. They apply to `NEXT_PUBLIC_GENLAYER_NETWORK`, or `studionet` when unset; the factory is used only if it is a v2 factory, and an RPC URL known to serve another network is ignored
- `NEXT_PUBLIC_PRIVY_APP_ID`, `NEXT_PUBLIC_PRIVY_CLIENT_ID` (optional)

Server-only `EVIDENCE_PROXY_URL_TEMPLATE` (optional) is the default evidence proxy the assistant suggests for posts on X. Network config lives in `src/lib/genlayer-config.ts`. Reads go to the node RPC (testnets: through `/api/genlayer-rpc/[network]`, a read-only method allowlist); writes go through the wallet with estimated fees.

## AI And GenLayer Boundaries

- Non-contract chat/assistant AI belongs in the root Next app using Vercel AI SDK and OpenRouter.
- Contract resolution AI stays inside GenLayer contracts through `gl.nondet.exec_prompt` and GenLayer equivalence principles.
- Do not move GenLayer contract AI calls into `/api/chat` or other Next route handlers.

## Contract ABI Caution

The public ABI is documented in `intelligent-contracts/CONTRACT_API.md`; the app, `scripts/deploy.ts`, `public/skill.md` and keepers depend on it. The app calls `create_oracle`, `get_contract_addresses`, `get_oracle_count`/`get_oracle`, `get_dict`, `get_attempt_count`/`get_attempt`, `resolve_with_attempt`, `expire`, `announce_void`/`cancel_void`/`execute_void` and `set_anchor` (see `src/lib/use-genlayer.ts`). Contract validation limits are mirrored in `src/lib/lint/constants.ts`; keep them in step.

If any of these change, update the GenLayer hooks, deploy script, and Python tests together.

## Local Guidance

- Prefer existing patterns in `src/lib` and `src/components`.
- Keep `/docs` as the branded Get Started page: try-it first, fork/deploy next, then compact reference sections.
- Use Zod schemas for user/API boundary validation.
- Keep route handlers in `src/app/api/**/route.ts`.
- Keep UI client behavior in client components.
- Do not run deployment commands as routine verification.
- `.claude/skills/` contains GenLayer-specific workflow notes adapted from `genlayerlabs/skills`; consult them when changing contracts, deployment behavior, or GenLayer testing.
- Source code is MIT licensed — see `LICENSE`. GenLayer trademarks, logos, product names, screenshots, brand assets, and marketing copy are not licensed for reuse without separate permission — see `NOTICE`. Do not add per-file license headers.
- Brand strings (GitHub URL, owner name, optional Discord) live in `src/lib/site-meta.ts`. Edit that file rather than hardcoding URLs in components or docs.

## Wizard Invariants (do not regress)

The Market Draft panel in `src/components/wizard/wizard-page.tsx` has rules that have been bug-fixed once already. Preserve them:

1. **Two validators, two purposes.** `parseOracleDraft` from `src/lib/oracle-config.ts` drives field-level error display (only flags present-but-malformed values). `parseOracleConfig` drives the deploy gate and paste-import. Never display strict-required errors when the field is empty and untouched.
2. **Errors gated by `visibleErrorKeys`.** Strict-required field errors only render once the field is in `touchedFields` (marked on blur, not on change), in `aiAttemptedKeys` (AI either populated it or returned a fully invalid draft), or `submitAttempted` was set by a Create click.
3. **Never clobber edits.** The `userHasEdited` flag gates whether a new AI draft auto-applies or queues as a pending banner. Don't replace this with focus-based or always-pending logic.
4. **Tool calls never silent.** The assistant prompt requires text alongside every `proposeOracleConfig` call; `synthesizeDraftConfirmation` in `MessageParts` is the UI fallback. Keep both.
5. **Sources tab toggle is non-destructive.** `switchMode` must not clear `dataSourceDomains` or `resolutionURLs`. The inactive list is cleared by `commitActiveMode` only when the user types non-empty content into the active list.

## Conventions

Use conventional commit prefixes: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`.

<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

<!-- BEGIN:nextjs-agent-upgrade -->

## Next.js upgrade reminders

Upgrade reminders emitted by this project's installed Next.js CLI during `next dev` or `next build` are part of the `experimental.agentUpgrade` workflow. Follow these reminders' instructions while respecting user instructions declining upgrades.

<!-- END:nextjs-agent-upgrade -->

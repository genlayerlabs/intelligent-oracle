# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with this repository.

## Project Overview

GenLayer Intelligent Oracle system — a single Next.js application for creating, deploying, and monitoring prediction-market oracles powered by GenLayer intelligent contracts. The app targets Testnet Bradbury by default (`defaultNetwork` in `public/oracle-meta.json`); a header switch selects Studio / Clarke / localnet.

## Module Structure

- `src/app` — Next.js App Router UI and route handlers, including `/`, `/assistant`, `/explorer`, `/oracle/[address]`, `/docs`, and `/api/chat`.
- `/docs` — branded Get Started page: try the hosted assistant first, then fork/deploy steps, then compact reference details.
- `src/components` — React UI components for the public landing/docs pages, assistant wizard, and explorer.
- `src/lib` — shared validation, the deterministic market lint (`src/lib/lint`, dependency-free, shared by wizard, `/api/chat` and agents), AI message parsing, GenLayer hooks, and display helpers.
- `docs/` — rule-writing guide, market spec JSON schema (copied to `public/market-spec.schema.json`) and sample specs (checked by `src/lib/samples.test.ts`).
- `intelligent-contracts/` — Intelligent Oracle v2 contracts for GenVM v0.6.0-rc17 (`py-genlayer:kzybg95x…`). Edit `src/`, run `python3 intelligent-contracts/build.py`, commit `dist/` too. Custom leader/validator consensus via `gl.vm.run_nondet`. ABI: `intelligent-contracts/CONTRACT_API.md`; errors: `intelligent-contracts/VERDICTS_AND_ERRORS.md`.
- `scripts/` — separate npm package (`genlayer-js` 2.2.0) for factory deployment and `load-check` on studionet / localnet / testnetBradbury / testnetClarke. Keep it outside root app commands unless the user explicitly wants to deploy.
- `tests/direct/` — Python direct-mode contract tests. CI: `.github/workflows/contracts.yml`.

## Build & Run

```bash
npm install
cp .env.example .env
npm run dev

npm run lint
npm run typecheck
npm run test
npm run build

# Or run the standard root verification sequence:
npm run check
```

Deploy contracts with:

```bash
cd scripts && npm install && cp .env.example .env && npm run deploy
```

## Claude Skills

Project-specific skills live in `.claude/skills/`. The GenLayer development skills were adapted from `genlayerlabs/skills` for this repo's layout:

- `write-contract` — edit `intelligent-contracts/` safely and keep the app/deploy ABI aligned.
- `genvm-lint` — run GenVM lint/schema/type checks against `intelligent-contracts/dist/*.py`.
- `direct-tests` — run and extend direct-mode pytest coverage under `tests/direct/`.
- `integration-tests` — plan intentional live Studio/testnet checks without treating them as routine verification.
- `genlayer-cli` — inspect networks, accounts, receipts, schemas, and deployed contracts.
- `deploy` — user-invoked factory deployment through the separate `scripts/` package.
- `verify` — standard root verification plus optional Python contract tests.

## Environment

- Server-only: `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_BASE_URL`. Used by `src/app/api/chat/route.ts` only.
- Server-only, optional: `EVIDENCE_PROXY_URL_TEMPLATE` (default evidence proxy for posts on X).
- Browser: `NEXT_PUBLIC_PRIVY_APP_ID`, optional `NEXT_PUBLIC_PRIVY_CLIENT_ID`. All GenLayer variables are optional: `public/oracle-meta.json` is bundled at build time and supplies the default network (`testnetBradbury`) and each network's factory and SourceCheck. Env overrides: `NEXT_PUBLIC_GENLAYER_NETWORK`, per-network `NEXT_PUBLIC_{STUDIONET,BRADBURY,CLARKE,LOCALNET}_FACTORY_ADDRESS` / `_SOURCE_CHECK_ADDRESS`, per-network read RPCs. See `.env.example`.
- Legacy single-network variables (`NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS`, alias `NEXT_PUBLIC_IC_REGISTRY_ADDRESS`, `NEXT_PUBLIC_GENLAYER_RPC_URL`, `NEXT_PUBLIC_GENLAYER_READ_RPC_URL`) apply to `NEXT_PUBLIC_GENLAYER_NETWORK`, or to `studionet` when it is unset — never to the bundled default. The factory alias is used only if it answers `get_oracle_count` (`src/lib/factory-check.ts`); a v1 factory falls back to `oracle-meta.json`. An RPC override whose host is a known RPC of another network is ignored.
- Reads (`gen_call`) need the node RPC; testnet reads go through `/api/genlayer-rpc/[network]` (no CORS upstream). Studio is read directly from the browser (rate limit ~30 requests/min per client): keep reads bounded (`src/lib/rpc-throttle.ts`) rather than proxying them, since a server proxy would share one IP's budget across all users. Writes go through the wallet with fees from `estimateTransactionFeesForWrite`. Wallet signing replaces any server-side bridge key — there is no bridge route or `BRIDGE_PRIVATE_KEY`. Without a Privy app id the app runs read-only.

## Tech Stack

- Frontend/runtime: Next.js 16 App Router, React 19, Tailwind v4.
- AI: Vercel AI SDK v6, `@ai-sdk/react`, `@openrouter/ai-sdk-provider`. Default model `openai/gpt-5-mini`.
- GenLayer: `genlayer-js` 2.2.0 in the app and in `scripts/`, plus Python GenVM contracts.
- Tests: Vitest for shared TypeScript helpers, pytest direct mode for contracts.
- Observability: Vercel Web Analytics + Speed Insights, mounted in `src/app/layout.tsx`.

## Wizard Architecture (`src/components/wizard/wizard-page.tsx`)

The wizard pairs a chat panel with a live "Market Draft" panel. Important rules to preserve:

- **Two-tier validation** (`src/lib/oracle-config.ts`).
  - `parseOracleDraft` (permissive, optional fields) drives per-field error display for *present-but-malformed* values.
  - `parseOracleConfig` (strict) drives the deploy gate, paste-import dialog, and the AI tool's `evaluateOracleConfig` server-side check.
  - Never run the strict schema against `OracleConfigCandidate` for display — that's what produced the original "Invalid input: expected string, received undefined" red-on-empty bug.
- **Error visibility gating.** Strict-required errors only render for keys in `visibleErrorKeys = touchedFields ∪ aiAttemptedKeys ∪ (submitAttempted ? ALL : ∅)`. `touchedFields` is marked **on blur**, not on change. AI-attempted is derived from the streaming candidate or set to ALL when the AI returns `status: "invalid"`.
- **Never clobber user edits.** The auto-apply effect uses `userHasEdited` to decide between auto-apply and pending-banner. Manual edits set the flag; `applyPendingDraft` and session reset clear it. Initial drafts and refinements when the user hasn't typed anything auto-apply silently.
- **Chat is never silent on a tool call.** The system prompt requires the AI to write text alongside every `proposeOracleConfig` call. If the model still skips it, `synthesizeDraftConfirmation` in `MessageParts` renders a synthetic confirmation line from the tool output. Don't remove the fallback even if the prompt seems "good enough".
- **Draft check.** `lintOracleDraft` (warnings/info from `src/lib/lint`, with the bundled Gym catalogue) renders in `LintPanel`; lint errors feed both zod schemas through `superRefine`. Invalid AI outputs carry `draft` so the panel shows what the AI tried.
- **v2 fields** (kind, outcomes 2–64, mode/no-event, tweet fields, settlement) live in `src/components/wizard/draft-fields.tsx`. Field errors are gated by `ERROR_VISIBILITY` in the wizard.
- **Sources field is commit-on-content.** Tab clicks between Domains / URLs are non-destructive. The inactive list is cleared only when the user types non-empty content into the active list. Don't add destructive `onUrlsChange([])` / `onDomainsChange([])` calls back into `switchMode`.

## Assistant Prompt (`src/lib/assistant-prompt.ts`)

Behavioral contract the AI is held to:

- Draft on the first turn whenever a topic is supplied. Use sensible defaults rather than asking. Refinement chips ("Add another source domain", "Tighten the rule", "Push the date back") are commitments, not questions — pick a specific change and re-draft.
- Every `proposeOracleConfig` call MUST be paired with a short text reply naming what changed and inviting edits on the right. This is enforced both by prompt and by the UI fallback in `MessageParts`.
- Source defaults come from the prompt's editorial list plus the Gym catalogue (live with snapshot fallback); the same catalogue feeds the lint the tool runs.
- Generic drafting rules (silent refund, catch-all outcome, public verifiability, deepest stable URL, 3–5 primary domains, original posts only, pinned events) are in the prompt and in `docs/rule-writing-guide.md`; keep them aligned with `src/lib/lint`.

## Git Conventions

Use conventional commits: `feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`.

## License

Source code is MIT licensed — see `LICENSE`.

GenLayer trademarks, logos, product names, screenshots, brand assets, and marketing copy are not licensed for reuse without separate permission — see `NOTICE`. Do not write "GenLayer Foundation" or "YeagerAI" as copyright holders anywhere.

Do not add per-file license headers. Brand/URL constants live in `src/lib/site-meta.ts` — edit there rather than hardcoding in components.

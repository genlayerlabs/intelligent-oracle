# Intelligent Oracle contracts (v2)

GenLayer intelligent contracts that resolve prediction markets from web evidence. Validators
each fetch the evidence and ask a model for a verdict, and the oracle settles only when they
agree on the outcome.

- **[CONTRACT_API.md](CONTRACT_API.md)**: the ABI (factory, common oracle methods, each kind).
- **[VERDICTS_AND_ERRORS.md](VERDICTS_AND_ERRORS.md)**: verdicts, statuses and the error taxonomy.

Runner: `py-genlayer:kzybg95x…` from GenVM **v0.6.0-rc17**, which GenLayer node v0.6.1 runs
on **Bradbury Phase 3** and **Clarke**. Hosted Studio (`studionet`) loads it too.

## What is in v2

| | |
|---|---|
| Kinds | The factory holds one oracle template per kind: `web` (web pages) and `tweet_proxy` (a post on X read through an evidence proxy). The factory owner adds or replaces kinds without redeploying the factory; a deployed oracle never changes |
| Resolution modes | `not_before_date` (resolve only after the date) and `event_before_deadline` (the event can resolve it early; "no event" only counts after the deadline) |
| Evidence (`web`) | `fixed_urls` (creator lists pages) or `domain_evidence_url` (resolver supplies a page on an allowed domain) |
| Multi-source | Per-page consensus verdicts, then a consensus aggregation pass. Unreadable pages count as unavailable instead of blocking the attempt |
| Consensus | Custom leader/validator pair: validators re-run the task and must reach the same normalized outcome |
| Errors | Tagged `[EXPECTED]` / `[EXTERNAL]` / `[TRANSIENT]` / `[LLM_ERROR]`, so flaky evidence is retryable and never leaves the oracle stuck |
| UNDETERMINED | Keeps the oracle `Active`; resolve again later |
| Attempts | Every completed attempt is logged; `resolve_with_attempt(url, key)` is idempotent per key |
| Resolve policy | Chosen at creation, immutable: `owner`, `allowlist`, `anyone`, `anyone_after_grace` |
| Void | Opt-in at creation. The owner announces a void with a reason, waits the creator's delay, then executes it: outcome `UNDETERMINED` (refund). It never picks a winner |
| Refund window | Opt-in at creation. Without a final outcome by `resolution_date + refund_after_seconds`, anyone can `expire()` the oracle to `Void` |
| Outcome code | `get_outcome_code()`: 0 pending, 1..N outcome index + 1, `2**128 - 1` void. Ready for an EVM consumer |
| Multi-outcome | 2 to 64 outcomes |
| Prompt hardening | Creator and caller text enter prompts as escaped JSON; fetched text is fenced; every prompt marks it all as data |

## Layout

```
intelligent-contracts/
  src/
    _header.py            runner pin + the only imports
    common/
      errors.py           error tags, error text helper
      text.py             URL/domain, outcome normalization, JSON, time helpers
      validation.py       creation-time checks (shared by every kind and the factory)
      consensus.py        leader/validator agreement, model call
      oracle_base.py      OracleBase: storage, policy, attempts, verdicts, void, views
    kinds/
      web.py              IntelligentOracle for web pages
      tweet_proxy.py      IntelligentOracle for posts on X
    factory.py            IntelligentOracleFactory
  build.py                src/ -> dist/
  dist/                   deployable single files (committed, generated)
```

### Why a build step

A GenLayer contract is deployed as one Python file, and the factory deploys each kind from
source text it stores, so every kind must be self-contained. The shared base is the larger
part of each kind, and copying it by hand into every kind would drift. `build.py`
concatenates `_header.py`, the shared modules and one kind module, in a fixed order, into
`dist/<Target>.py`. `src/` modules have no imports of their own; the header has them all.

Within a built file the kind class is `class IntelligentOracle(OracleBase, gl.contract.Contract)`.
GenVM collects storage fields with `typing.get_type_hints` and public methods with
`inspect.getmembers`, so both come through the plain `OracleBase` mixin. This was checked on
real GenVM: Studio's schema endpoint and a constructor dry run (`gen_call`) on Bradbury, and
the direct-mode tests. The kind module ends with `del OracleBase`, because genvm-lint's
validator takes the first class with public methods as the contract.

Alternatives considered: the multi-file runner (`py-genlayer-multi`) deploys a zip, which a
factory cannot hold as a string and which nothing here needs; separate hand-maintained files
would duplicate about 80% of the code per kind.

`dist/` is committed so the deployed bytes are reviewable. CI fails if it does not match `src/`.
`dist/` is minified (`python-minifier`, in `tests/requirements.txt`): on Bradbury the
`create_oracle` deploy message (kind code + market kwargs) must fit in 30,600 bytes, so the
commented ~36 KB kinds could not be created. Read `src/` for the commented code. See
`CONTRACT_API.md` for the limits.

### Adding a kind

1. Add `src/kinds/<kind>.py` defining `class IntelligentOracle(OracleBase, gl.contract.Contract)`
   with keyword-friendly constructor parameters, `_init_common(...)`, `_resolve_evidence`
   and `_kind_dict`. End it with `del OracleBase`.
2. Add a target in `build.py` (`TARGETS`, `KINDS`) and in `scripts/deploy.ts` (`KINDS`).
3. Build, lint, test, then on a live factory: `add_kind("<kind>", <dist source>)`.

## Develop

```bash
python3 intelligent-contracts/build.py           # after any change in src/
python3 intelligent-contracts/build.py --check   # CI: dist/ matches src/

# Lint and validate against the pinned runner (genvm-linter 0.11.0 cannot load v0.6 runners)
python3 -m pip install "genvm-linter==0.11.1rc2"
export GENVM_REPO=genlayerlabs/genvm-manager GENVM_VERSION=v0.6.0-rc17
for c in intelligent-contracts/dist/*.py; do genvm-lint check "$c"; done

# Direct-mode tests (Python 3.12; first run downloads the GenVM v0.6.0-rc17 runners, ~1 GB)
python3.12 -m venv .venv && . .venv/bin/activate
python -m pip install -r tests/requirements.txt
python -m pytest -c tests/pytest.ini tests/direct
```

`tests/direct/conftest.py` documents two shims for gaps between genlayer-test 0.30.2 and the
v0.6 SDK (raw JSON model replies; in-contract deploys and address prediction).

## Deploy

```bash
cd scripts && npm install && cp .env.example .env
NETWORK=testnetBradbury npm run load-check     # no key, no transaction
NETWORK=testnetBradbury PRIVATE_KEY=0x... npm run deploy
```

`deploy` deploys the factory, adds each kind in its own transaction (a Bradbury transaction
is capped at 32M gas, about 40 KB of payload), verifies `get_kinds()`, and writes the network's `NEXT_PUBLIC_<NETWORK>_FACTORY_ADDRESS` to
the app's `.env.local`. Networks: `studionet` (default; ephemeral key allowed), `localnet`,
`testnetBradbury`, `testnetClarke`.

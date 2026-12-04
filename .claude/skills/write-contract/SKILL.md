---
name: write-contract
description: Write production-quality GenLayer intelligent contracts for this intelligent-oracle repo.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Grep
  - Glob
---

# Write Intelligent Contract

Use this skill for changes under `intelligent-contracts/`. Read
`intelligent-contracts/README.md` (layout, build, kinds) and `CONTRACT_API.md` (the ABI) first.

## Layout and build

- Edit `intelligent-contracts/src/`, never `dist/` by hand.
  - `_header.py`: the runner pin and **all** imports. `src/` modules have no imports of their own.
  - `common/`: errors, text helpers, validation, consensus, and the `OracleBase` mixin (storage, policy, attempts, void, views).
  - `kinds/<kind>.py`: `class IntelligentOracle(OracleBase, gl.contract.Contract)`, ending in `del OracleBase`.
  - `factory.py`: `IntelligentOracleFactory`.
- `python3 intelligent-contracts/build.py` regenerates `dist/`. Commit both. CI runs `build.py --check`.
- One `Contract` subclass per built file.

## Runner pin

Every built file starts with:

```python
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

```

That is GenVM v0.6.0-rc17, which node v0.6.1 runs on Bradbury Phase 3 and Clarke. The blank
line after it is required: GenVM parses every leading comment line as the header. Never use
`py-genlayer:test`, `latest`, or an unpinned runner.

## v0.6 SDK idioms used here

- `import genlayer as gl`; `gl.contract.Contract`; storage types from `genlayer.storage`.
- Nondeterminism: `gl.vm.run_nondet(leader_fn, validator_fn)`. The leader function must be a
  named local `def` passed directly, or genvm-lint cannot see the nondet calls inside it.
- Errors: raise through `_fail(TAG, msg)` with a tag from `common/errors.py`. Keep messages
  stable: validators compare `[EXPECTED]` / `[EXTERNAL]` messages exactly, and tests and the
  app read them. Document new ones in `VERDICTS_AND_ERRORS.md`.
- Time: `_tx_now()` (from `gl.message.datetime`), never wall-clock time.
- Prompts: creator/caller text through `_data_json`, fetched text through `_fence_untrusted`.

## ABI

`CONTRACT_API.md` is the contract with the app, `scripts/deploy.ts`, `public/skill.md` and
keepers. Any ABI change updates it, the app, the tests and the deploy script
together. Storage layout: append new fields only.

## Verify

```bash
python3 intelligent-contracts/build.py
GENVM_REPO=genlayerlabs/genvm-manager GENVM_VERSION=v0.6.0-rc17 \
  genvm-lint check intelligent-contracts/dist/<File>.py    # genvm-linter==0.11.1rc2
python -m pytest -c tests/pytest.ini tests/direct
cd scripts && NETWORK=testnetBradbury npm run load-check   # real GenVM, no transaction
```

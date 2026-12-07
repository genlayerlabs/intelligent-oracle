---
name: genvm-lint
description: Validate this repo's GenLayer intelligent contracts with the GenVM linter.
allowed-tools:
  - Bash
  - Read
---

# GenVM Lint

Use this skill whenever `intelligent-contracts/` changes.

Lint the **built** files in `intelligent-contracts/dist/` (the `src/` modules are fragments
and do not lint alone). Rebuild first:

```bash
python3 intelligent-contracts/build.py
```

## Setup

The contracts pin a GenVM v0.6.0-rc17 runner, shipped as a `.zip`. `genvm-linter` 0.11.0
lints but cannot validate against it; use 0.11.1rc2 and point it at the v0.6 release:

```bash
python -m pip install "genvm-linter==0.11.1rc2"
export GENVM_REPO=genlayerlabs/genvm-manager GENVM_VERSION=v0.6.0-rc17
```

## Required workflow

```bash
for c in intelligent-contracts/dist/*.py; do genvm-lint check "$c"; done
```

Useful: `genvm-lint check <file> --json`, `genvm-lint schema <file> --json` for the ABI.

## What to watch

- Nondet calls must sit in a named local function passed directly to `gl.vm.run_nondet`.
- The validator takes the first class with public methods as the contract: kind modules end
  with `del OracleBase`.
- Lint failures block deploy.

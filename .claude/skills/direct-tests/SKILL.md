---
name: direct-tests
description: Write and run fast direct-mode pytest tests for this repo's GenLayer intelligent contracts.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
---

# Direct Mode Tests

Contract tests live in `tests/direct/` and run the built `intelligent-contracts/dist/` files
on GenVM v0.6.0-rc17 with `genlayer-test` 0.30.2.

## Setup and run

```bash
python3.12 -m venv .venv && . .venv/bin/activate
python -m pip install -r tests/requirements.txt
python3 intelligent-contracts/build.py
python -m pytest -c tests/pytest.ini tests/direct
```

The first run downloads the v0.6.0-rc17 runners (~1 GB) into `~/.cache/gltest-direct`.
`conftest.py` defaults `GENVM_VERSION` to `v0.6.0-rc17`.

## Fixtures (`tests/direct/conftest.py`)

- `env`: the VM with strict mocks, owner/alice/bob addresses, time warped to `NOW`,
  `env.prompts` (every prompt the model saw), `env.deploys` (factory deploy messages).
- `deploy_web(**overrides)`, `deploy_tweet(**overrides)`, `deploy_factory(kinds=None)`.
- Helpers: `mock_page`, `mock_verdict`, `mock_post`, `post_id_at`, `kind_sources`,
  `allow_another_contract(vm)`.

Shims, documented in `conftest.py`: the LLM mock returns raw text (the v0.6 SDK parses JSON
itself); in-contract deploys are captured and `Salted.resolve` is patched; only one contract
loads per VM unless `allow_another_contract` resets it.

## Validator paths

Direct mode runs the leader. To exercise the validator, use the helpers in
`test_consensus.py` (replay the captured validator with the same or a different mock).

## What to cover

Constructor validation, each kind's evidence rules, policies, attempt idempotency, error
tags, void and expiry, outcome codes, multi-outcome markets, prompt fencing, factory kinds.

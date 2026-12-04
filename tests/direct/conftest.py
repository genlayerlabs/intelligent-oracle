"""Direct-mode fixtures for the Intelligent Oracle v2 contracts (genlayer-test).

Tests run against the built single-file contracts in intelligent-contracts/dist/, with
the exact GenVM runner they pin (py-genlayer kzybg…, GenVM v0.6.0-rc17).

Two shims cover gaps between genlayer-test 0.30.2 and the rc17 SDK:
- the LLM mock pre-parses JSON replies, but rc17 exec_prompt(response_format="json")
  expects the raw text and parses it itself, so the mock is made to return raw text;
- contract deploys from inside a contract (EmitInternalDeployMessage) and the
  settlement-chain address prediction (Salted.resolve) are not simulated, so the
  deploy message is captured and the prediction is stubbed.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

os.environ.setdefault("GENVM_VERSION", "v0.6.0-rc17")

from gltest.direct import wasi_mock  # noqa: E402
from gltest.direct.loader import create_address  # noqa: E402
from gltest.direct.sdk_loader import setup_sdk_paths  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
CONTRACTS = REPO / "intelligent-contracts"
DIST = CONTRACTS / "dist"
WEB = DIST / "IntelligentOracleWeb.py"
TWEET = DIST / "IntelligentOracleTweetProxy.py"
FACTORY = DIST / "IntelligentOracleFactory.py"
GENVM_VERSION = os.environ["GENVM_VERSION"]

# Transaction time used by default. Markets in the fixtures resolve on 2026-05-01.
NOW = "2026-06-01T12:00:00Z"
BEFORE = "2026-04-01T12:00:00Z"

PER_SOURCE = r"from one web page"
AGGREGATE = r"from several sources"
JUROR = r"impartial juror"


def _raw_llm(vm, data):
    prompt = data.get("prompt", "")
    seen = getattr(vm, "_seen_prompts", None)
    if seen is not None:
        seen.append(prompt)
    reply = vm._match_llm_mock(prompt)
    if reply is not None:
        return {"ok": reply}
    return _ORIGINAL_LLM(vm, data)


_ORIGINAL_LLM = wasi_mock._handle_llm_request


@pytest.fixture(autouse=True)
def _raw_llm_replies(monkeypatch):
    monkeypatch.setattr(wasi_mock, "_handle_llm_request", _raw_llm)


@pytest.fixture
def env(direct_vm, monkeypatch):
    setup_sdk_paths(WEB, GENVM_VERSION)
    from genlayer.types import Address

    owner = Address(direct_vm.sender)
    direct_vm.sender = owner
    direct_vm.check_pickling = True
    direct_vm.strict_mocks = True
    direct_vm.warp(NOW)

    deploys: list = []

    def hook(vm, request):
        if "EmitInternalDeployMessage" in request:
            deploys.append(request["EmitInternalDeployMessage"])
            return {"ok": None}
        return None

    direct_vm._gl_call_hook = hook
    direct_vm._seen_prompts = []

    return SimpleNamespace(
        vm=direct_vm,
        Address=Address,
        owner=owner,
        alice=Address(create_address("alice")),
        bob=Address(create_address("bob")),
        deploys=deploys,
        prompts=direct_vm._seen_prompts,
    )


def _hex(addr) -> str:
    return addr.as_hex if hasattr(addr, "as_hex") else str(addr)


WEB_DEFAULTS = {
    "prediction_market_id": "m-1",
    "title": "Did the release ship?",
    "description": "Resolves on the vendor's status page.",
    "potential_outcomes": ["Yes", "No"],
    "rules": ["Yes if the status page says the release shipped."],
    "resolution_urls": ["https://status.example.com/release"],
    "resolution_date": "2026-05-01",
}

TWEET_DEFAULTS = {
    "prediction_market_id": "m-2",
    "title": "Will @alice_dev mention AGI in her next post?",
    "description": "Resolves on the next original post after the anchor.",
    "potential_outcomes": ["Yes", "No"],
    "rules": ["Yes if the post mentions AGI."],
    "resolution_date": "2027-01-01",
    "target_handle": "alice_dev",
    "evidence_proxy_url": "https://evidence.example.com/api/post?url={url}",
    "no_event_sentinel": "no-event",
    "no_event_outcome": "No",
}


@pytest.fixture
def deploy_web(env, direct_deploy):
    def deploy(**overrides):
        params = dict(WEB_DEFAULTS)
        params["owner"] = env.owner.as_hex
        params.update(overrides)
        return direct_deploy(str(WEB), sdk_version=GENVM_VERSION, **params)

    return deploy


@pytest.fixture
def deploy_tweet(env, direct_deploy):
    def deploy(**overrides):
        params = dict(TWEET_DEFAULTS)
        params["owner"] = env.owner.as_hex
        params.update(overrides)
        return direct_deploy(str(TWEET), sdk_version=GENVM_VERSION, **params)

    return deploy


def kind_sources() -> dict:
    return {
        "web": WEB.read_text(encoding="utf-8"),
        "tweet_proxy": TWEET.read_text(encoding="utf-8"),
    }


@pytest.fixture
def deploy_factory(env, direct_deploy, monkeypatch):
    def deploy(kinds: dict | None = None):
        factory = direct_deploy(
            str(FACTORY), kind_sources() if kinds is None else kinds, sdk_version=GENVM_VERSION
        )
        contract_module = sys.modules["genlayer.contract"]

        def predicted(self):
            return env.Address(bytes([0xA1] * 12) + int(self.salt_nonce).to_bytes(8, "big"))

        monkeypatch.setattr(contract_module.Salted, "resolve", predicted)
        return factory

    return deploy


def allow_another_contract(vm) -> None:
    """Direct mode runs one contract per VM: the SDK registers a single Contract subclass
    and all storage shares one root. Reset both to load a second contract (an oracle built
    from a factory deploy message) in the same test. The first contract is unusable after."""
    from gltest.direct.vm import InmemManager

    sys.modules["genlayer.contract"].__known_contract__ = None
    vm._storage = InmemManager()


# ---- mock helpers ---------------------------------------------------------------------


def mock_page(vm, url_pattern: str, text: str) -> None:
    vm.mock_web(url_pattern, {"status": 200, "body": text})


def mock_verdict(vm, prompt_pattern: str, outcome: str, **extra) -> None:
    reply = {"outcome": outcome, "reasoning": f"Evidence says {outcome}."}
    reply.update(extra)
    vm.mock_llm(prompt_pattern, json.dumps(reply))


def mock_post(vm, status: int = 200, body: str = "AGI is near. Alice (@alice_dev)") -> None:
    vm.mock_web(r"evidence\.example\.com/api/post", {"status": status, "body": body})


def post_id_at(iso: str, seq: int = 0) -> str:
    """An X post id whose embedded timestamp is ``iso``."""
    from datetime import datetime

    millis = int(datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp() * 1000)
    return str(((millis - 1288834974657) << 22) + seq)

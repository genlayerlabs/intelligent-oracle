"""Factory: kinds held as templates, owner-only kind management, create_oracle (C13),
registry, v1-compatible entry point."""

import pytest

from conftest import (
    GENVM_VERSION,
    PER_SOURCE,
    TWEET,
    WEB,
    allow_another_contract,
    kind_sources,
    mock_page,
    mock_verdict,
)

WEB_PARAMS = {
    "prediction_market_id": "m-1",
    "title": "Did the release ship?",
    "description": "Resolves on the vendor's status page.",
    "potential_outcomes": ["Yes", "No"],
    "rules": ["Yes if the status page says it shipped."],
    "resolution_urls": ["https://status.example.com/release"],
    "resolution_date": "2026-05-01",
    "resolve_policy": "anyone_after_grace",
    "grace_seconds": 86400,
}


def test_constructor_stores_kinds_and_owner(env, deploy_factory):
    factory = deploy_factory()
    assert factory.get_kinds() == ["tweet_proxy", "web"]
    assert factory.get_kind_code("web") == WEB.read_text(encoding="utf-8")
    assert factory.get_owner().lower() == env.owner.as_hex.lower()
    assert factory.get_contract_addresses() == []
    assert factory.get_oracle_count() == 0


def test_constructor_accepts_no_kinds_then_add_kind(env, deploy_factory):
    factory = deploy_factory({})
    assert factory.get_kinds() == []
    with env.vm.expect_revert("Unknown kind"):
        factory.create_oracle("web", WEB_PARAMS)
    factory.add_kind("web", kind_sources()["web"])
    factory.create_oracle("web", WEB_PARAMS)
    assert factory.get_oracle_count() == 1


def test_kind_management_is_owner_only(env, deploy_factory):
    factory = deploy_factory({"web": kind_sources()["web"]})
    tweet_code = TWEET.read_text(encoding="utf-8")
    with env.vm.prank(env.alice):
        with env.vm.expect_revert("unauthorized"):
            factory.add_kind("tweet_proxy", tweet_code)
        with env.vm.expect_revert("unauthorized"):
            factory.set_kind("web", tweet_code)

    factory.add_kind("tweet_proxy", tweet_code)
    assert factory.get_kinds() == ["web", "tweet_proxy"]
    with env.vm.expect_revert("Kind already exists"):
        factory.add_kind("tweet_proxy", tweet_code)
    with env.vm.expect_revert("Unknown kind"):
        factory.set_kind("sports", tweet_code)


@pytest.mark.parametrize(
    "kind, code, message",
    [
        ("Web", "x", "Invalid kind name"),
        ("web-2", "x", "Invalid kind name"),
        ("web2", "class IntelligentOracle(gl.contract.Contract): pass", "pinned runner header"),
        ("web2", '# { "Depends": "py-genlayer:abc" }\nclass Other: pass', "must define IntelligentOracle"),
    ],
)
def test_add_kind_validates_name_and_code(env, deploy_factory, kind, code, message):
    factory = deploy_factory()
    with env.vm.expect_revert(message):
        factory.add_kind(kind, code)


def test_set_kind_affects_only_new_oracles(env, deploy_factory):
    factory = deploy_factory()
    factory.create_oracle("web", WEB_PARAMS)
    patched = kind_sources()["web"] + "\n# patched\n"
    factory.set_kind("web", patched)
    factory.create_oracle("web", dict(WEB_PARAMS, prediction_market_id="m-2"))
    assert env.deploys[0]["code"] != env.deploys[1]["code"]
    assert env.deploys[1]["code"] == patched.encode("utf-8")


def test_create_oracle_deploys_on_finalized_with_the_caller_as_owner(env, deploy_factory):
    factory = deploy_factory()
    with env.vm.prank(env.alice):
        address = factory.create_oracle("web", WEB_PARAMS)

    assert address.lower() == "0xa1a1a1a1a1a1a1a1a1a1a1a10000000000000001"
    message = env.deploys[0]
    assert message["on"] == "finalized"
    assert message["salt_nonce"] == 1
    assert message["code"] == WEB.read_text(encoding="utf-8").encode("utf-8")
    kwargs = message["calldata"]["kwargs"]
    assert kwargs["owner"] == env.alice
    assert kwargs["resolve_policy"] == "anyone_after_grace"

    assert factory.get_contract_addresses() == [address]
    assert factory.get_oracle_count() == 1
    entry = factory.get_oracle(0)
    assert entry["kind"] == "web"
    assert entry["prediction_market_id"] == "m-1"
    assert entry["owner"].lower() == env.alice.as_hex.lower()


def test_the_deploy_message_builds_a_working_oracle(env, deploy_factory, direct_deploy):
    """Replay the captured deploy: the kwargs the factory emits construct the kind."""
    factory = deploy_factory()
    with env.vm.prank(env.alice):
        factory.create_oracle("web", WEB_PARAMS)
    kwargs = dict(env.deploys[0]["calldata"]["kwargs"])

    allow_another_contract(env.vm)
    oracle = direct_deploy(str(WEB), sdk_version=GENVM_VERSION, **kwargs)
    state = oracle.get_dict()
    assert state["potential_outcomes"] == ["Yes", "No"]
    assert state["owner"].lower() == env.alice.as_hex.lower()
    assert state["resolve_policy"] == "anyone_after_grace"

    mock_page(env.vm, r"status\.example\.com", "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    with env.vm.prank(env.alice):
        oracle.resolve_with_attempt("", "k1")
    assert oracle.get_outcome_code() == 1


def test_create_tweet_proxy_oracle(env, deploy_factory, direct_deploy):
    factory = deploy_factory()
    params = {
        "prediction_market_id": "t-1",
        "title": "Will @alice_dev mention AGI?",
        "description": "Next post after the anchor.",
        "potential_outcomes": ["Yes", "No"],
        "rules": ["Yes if the post mentions AGI."],
        "resolution_date": "2027-01-01",
        "target_handle": "alice_dev",
        "evidence_proxy_url": "https://evidence.example.com/api/post?url={url}",
        "no_event_sentinel": "no-event",
        "no_event_outcome": "No",
    }
    factory.create_oracle("tweet_proxy", params)
    message = env.deploys[0]
    assert message["code"] == TWEET.read_text(encoding="utf-8").encode("utf-8")
    allow_another_contract(env.vm)
    oracle = direct_deploy(str(TWEET), sdk_version=GENVM_VERSION, **message["calldata"]["kwargs"])
    assert oracle.get_dict()["kind"] == "tweet_proxy"


def test_salts_and_registry_grow_per_oracle(env, deploy_factory):
    factory = deploy_factory()
    a = factory.create_oracle("web", WEB_PARAMS)
    b = factory.create_oracle("web", dict(WEB_PARAMS, prediction_market_id="m-2"))
    assert a != b
    assert [m["salt_nonce"] for m in env.deploys] == [1, 2]
    assert factory.get_contract_addresses() == [a, b]


@pytest.mark.parametrize(
    "kind, params, message",
    [
        ("sports", WEB_PARAMS, "Unknown kind"),
        ("web", dict(WEB_PARAMS, owner="0x0000000000000000000000000000000000000001"), "must not set owner"),
        ("web", dict(WEB_PARAMS, potential_outcomes=["Only"]), "At least two potential outcomes"),
        ("web", dict(WEB_PARAMS, resolve_policy="allowlist"), "at least one resolver"),
        ("web", dict(WEB_PARAMS, resolution_date=""), "Missing required fields"),
    ],
)
def test_create_oracle_rejects_bad_input_before_deploying(env, deploy_factory, kind, params, message):
    factory = deploy_factory()
    with env.vm.expect_revert(message):
        factory.create_oracle(kind, params)
    assert env.deploys == []
    assert factory.get_oracle_count() == 0


def test_v1_entry_point_creates_an_anyone_web_oracle(env, deploy_factory):
    factory = deploy_factory()
    address = factory.create_new_prediction_market(
        "0",
        "Spain vs Italy",
        "Match outcome",
        ["Spain", "Italy", "Draw"],
        ["Official score"],
        [],
        ["https://example.com/results"],
        "2024-06-21",
    )
    kwargs = env.deploys[0]["calldata"]["kwargs"]
    assert kwargs["resolve_policy"] == "anyone"
    assert kwargs["resolution_date"] == "2024-06-21"
    assert factory.get_oracle(0)["kind"] == "web"
    assert factory.get_contract_addresses() == [address]


def test_transfer_ownership(env, deploy_factory):
    factory = deploy_factory()
    factory.transfer_ownership(env.bob.as_hex)
    assert factory.get_owner().lower() == env.bob.as_hex.lower()
    with env.vm.expect_revert("unauthorized"):
        factory.add_kind("web2", kind_sources()["web"])

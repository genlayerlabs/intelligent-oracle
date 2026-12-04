"""Resolve policy (C12) and the attempt log with idempotent attempt keys (C11)."""

import pytest

from conftest import PER_SOURCE, mock_page, mock_verdict

STATUS_URL = r"status\.example\.com/release"


def _mock_yes(env):
    mock_page(env.vm, STATUS_URL, "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")


# ---- resolve policy --------------------------------------------------------------------


def test_owner_policy_rejects_everyone_else(env, deploy_web):
    oracle = deploy_web()
    with env.vm.prank(env.alice):
        with env.vm.expect_revert("[EXPECTED] unauthorized"):
            oracle.resolve("")
        with env.vm.expect_revert("unauthorized"):
            oracle.resolve_with_attempt("", "a1")
    assert oracle.get_attempt_count() == 0


def test_owner_passed_explicitly_controls_the_oracle(env, deploy_web):
    oracle = deploy_web(owner=env.alice.as_hex)
    with env.vm.expect_revert("unauthorized"):
        oracle.resolve("")  # the deployer is not the owner
    _mock_yes(env)
    with env.vm.prank(env.alice):
        oracle.resolve("")
    assert oracle.get_status() == "Resolved"


def test_allowlist_policy(env, deploy_web):
    oracle = deploy_web(resolve_policy="allowlist", resolvers=[env.alice.as_hex])
    with env.vm.prank(env.bob):
        with env.vm.expect_revert("unauthorized"):
            oracle.resolve("")
    _mock_yes(env)
    with env.vm.prank(env.alice):
        oracle.resolve("")
    assert oracle.get_status() == "Resolved"
    assert oracle.get_attempt(0)["caller"].lower() == env.alice.as_hex.lower()


def test_anyone_policy(env, deploy_web):
    oracle = deploy_web(resolve_policy="anyone")
    _mock_yes(env)
    with env.vm.prank(env.bob):
        oracle.resolve("")
    assert oracle.get_status() == "Resolved"


def test_anyone_after_grace_policy(env, deploy_web):
    # resolution_date 2026-05-01; grace of 40 days opens it to everyone on 2026-06-10.
    oracle = deploy_web(
        resolve_policy="anyone_after_grace",
        grace_seconds=40 * 24 * 3600,
        resolvers=[env.alice.as_hex],
    )
    _mock_yes(env)
    with env.vm.prank(env.bob):
        with env.vm.expect_revert("unauthorized"):
            oracle.resolve_with_attempt("", "bob-early")
    with env.vm.prank(env.alice):
        oracle.resolve_with_attempt("", "alice-early")  # allowlisted resolvers need no grace
    assert oracle.get_status() == "Resolved"


def test_anyone_after_grace_opens_to_everyone(env, deploy_web):
    oracle = deploy_web(resolve_policy="anyone_after_grace", grace_seconds=40 * 24 * 3600)
    env.vm.warp("2026-06-10T00:00:00Z")
    _mock_yes(env)
    with env.vm.prank(env.bob):
        oracle.resolve("")
    assert oracle.get_status() == "Resolved"


def test_policy_does_not_bypass_the_resolution_date(env, deploy_web):
    oracle = deploy_web(resolve_policy="anyone")
    env.vm.warp("2026-04-01T00:00:00Z")
    with env.vm.prank(env.bob):
        with env.vm.expect_revert("before the resolution date"):
            oracle.resolve("")


def test_set_anchor_is_owner_only(env, deploy_tweet):
    oracle = deploy_tweet(resolve_policy="anyone")
    with env.vm.prank(env.alice):
        with env.vm.expect_revert("unauthorized"):
            oracle.set_anchor("https://x.com/alice_dev/status/1")


# ---- attempt log and idempotency ----------------------------------------------------------


def test_same_key_same_evidence_is_a_no_op(env, deploy_web):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["example.com"])
    mock_page(env.vm, r"example\.com", "Ambiguous.")
    mock_verdict(env.vm, PER_SOURCE, "UNDETERMINED")
    url = "https://example.com/a"

    oracle.resolve_with_attempt(url, "attempt-1")
    assert oracle.get_attempt_count() == 1
    prompts = len(env.prompts)

    oracle.resolve_with_attempt(url, "attempt-1")
    assert oracle.get_attempt_count() == 1
    assert len(env.prompts) == prompts  # nothing fetched or asked again

    with env.vm.expect_revert("attempt_key already used for different evidence"):
        oracle.resolve_with_attempt("https://example.com/b", "attempt-1")


def test_replaying_the_resolving_key_after_resolution_is_a_no_op(env, deploy_web):
    oracle = deploy_web()
    _mock_yes(env)
    oracle.resolve_with_attempt("", "k")
    oracle.resolve_with_attempt("", "k")
    assert oracle.get_attempt_count() == 1
    with env.vm.expect_revert("already final"):
        oracle.resolve_with_attempt("", "another-key")


def test_resolve_without_a_key_gets_automatic_keys(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Unclear.")
    mock_verdict(env.vm, PER_SOURCE, "UNDETERMINED")
    oracle.resolve("")
    oracle.resolve("")
    assert [oracle.get_attempt(i)["attempt_key"] for i in range(2)] == ["auto:1", "auto:2"]


def test_auto_prefix_is_reserved(env, deploy_web):
    oracle = deploy_web()
    with env.vm.expect_revert("reserved"):
        oracle.resolve_with_attempt("", "auto:7")


def test_get_attempt_bounds(env, deploy_web):
    oracle = deploy_web()
    with env.vm.expect_revert("out of range"):
        oracle.get_attempt(0)


@pytest.mark.parametrize("key", ["x" * 201])
def test_attempt_key_length_is_bounded(env, deploy_web, key):
    oracle = deploy_web()
    with env.vm.expect_revert("attempt_key is too long"):
        oracle.resolve_with_attempt("", key)

"""Admin void (announce, delay, execute; never a winner), refund-window expiry, and the
outcome code (C18)."""

import pytest

from conftest import PER_SOURCE, mock_page, mock_verdict

VOID_CODE = 2**128 - 1
DAY = 24 * 3600


@pytest.fixture
def voidable(deploy_web):
    return deploy_web(allow_admin_void=True, void_delay_seconds=DAY)


def test_void_is_unavailable_unless_enabled_at_creation(env, deploy_web):
    oracle = deploy_web()
    with env.vm.expect_revert("Admin void is not enabled"):
        oracle.announce_void("source went offline")


def test_announce_then_execute_after_the_delay(env, voidable):
    voidable.announce_void("The settling source was taken down.")
    state = voidable.get_dict()
    assert state["void_announced_at"] == "2026-06-01T12:00:00Z"
    assert state["void_executable_at"] == "2026-06-02T12:00:00Z"
    assert state["status"] == "Active"

    with env.vm.expect_revert("delay has not passed"):
        voidable.execute_void()

    env.vm.warp("2026-06-02T12:00:00Z")
    voidable.execute_void()
    state = voidable.get_dict()
    assert state["status"] == "Void"
    assert state["outcome"] == "UNDETERMINED"
    assert state["void_kind"] == "admin"
    assert state["void_reason"] == "The settling source was taken down."
    assert voidable.get_outcome_code() == VOID_CODE
    assert [entry["action"] for entry in state["admin_log"]] == ["void_announced", "void_executed"]


def test_void_is_owner_only_and_needs_a_reason(env, voidable):
    with env.vm.prank(env.alice):
        with env.vm.expect_revert("unauthorized"):
            voidable.announce_void("mine now")
    with env.vm.expect_revert("reason is required"):
        voidable.announce_void("   ")
    voidable.announce_void("reason")
    with env.vm.expect_revert("already announced"):
        voidable.announce_void("again")
    env.vm.warp("2026-06-03T00:00:00Z")
    with env.vm.prank(env.alice):
        with env.vm.expect_revert("unauthorized"):
            voidable.execute_void()


def test_cancel_void(env, voidable):
    voidable.announce_void("oops")
    voidable.cancel_void()
    assert voidable.get_dict()["void_announced_at"] == ""
    env.vm.warp("2026-06-03T00:00:00Z")
    with env.vm.expect_revert("No void is announced"):
        voidable.execute_void()
    assert [e["action"] for e in voidable.get_dict()["admin_log"]] == ["void_announced", "void_cancelled"]


def test_resolution_during_the_delay_wins_and_blocks_the_void(env, voidable):
    voidable.announce_void("source looks stale")
    mock_page(env.vm, r"status\.example\.com", "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    voidable.resolve("")
    env.vm.warp("2026-06-03T00:00:00Z")
    with env.vm.expect_revert("already final"):
        voidable.execute_void()
    assert voidable.get_outcome_code() == 1


def test_void_oracle_cannot_be_resolved(env, voidable):
    voidable.announce_void("gone")
    env.vm.warp("2026-06-03T00:00:00Z")
    voidable.execute_void()
    with env.vm.expect_revert("already final"):
        voidable.resolve("")


def test_expire_after_the_refund_window(env, deploy_web):
    oracle = deploy_web(refund_after_seconds=60 * DAY)  # 2026-05-01 + 60 days = 2026-06-30
    with env.vm.expect_revert("refund window has not elapsed"):
        oracle.expire()
    env.vm.warp("2026-06-30T00:00:00Z")
    with env.vm.prank(env.bob):  # anyone
        oracle.expire()
    state = oracle.get_dict()
    assert state["status"] == "Void"
    assert state["void_kind"] == "expired"
    assert oracle.get_outcome_code() == VOID_CODE


def test_expire_is_off_by_default(env, deploy_web):
    oracle = deploy_web()
    env.vm.warp("2030-01-01T00:00:00Z")
    with env.vm.expect_revert("no refund window"):
        oracle.expire()


def test_outcome_code_stays_zero_until_final(env, deploy_web):
    oracle = deploy_web(potential_outcomes=["A", "B", "C"])
    assert oracle.get_outcome_code() == 0
    mock_page(env.vm, r"status\.example\.com", "?")
    mock_verdict(env.vm, PER_SOURCE, "UNDETERMINED")
    oracle.resolve("")
    assert oracle.get_outcome_code() == 0
    env.vm.clear_mocks()
    mock_page(env.vm, r"status\.example\.com", "?")
    mock_verdict(env.vm, PER_SOURCE, "ERROR")
    oracle.resolve("")
    assert oracle.get_outcome_code() == 0
    env.vm.clear_mocks()
    mock_page(env.vm, r"status\.example\.com", "B won")
    mock_verdict(env.vm, PER_SOURCE, "B")
    oracle.resolve("")
    assert oracle.get_outcome_code() == 2
    assert oracle.get_dict()["outcome_code"] == 2

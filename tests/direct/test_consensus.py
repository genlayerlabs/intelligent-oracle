"""Leader/validator agreement on the normalized outcome and the error taxonomy (C8, C9).

run_validator replays the captured validator. ``leader_error`` makes the leader look like
it raised gl.vm.UserError(<message>); on GenVM v0.6 the message lives in ``.data``.
"""

import pytest

from conftest import PER_SOURCE, mock_page, mock_verdict

STATUS_URL = r"status\.example\.com/release"


@pytest.fixture
def resolved(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve("")
    env.vm.clear_mocks()
    return oracle


def test_agrees_on_the_same_outcome_with_different_reasoning(env, resolved):
    mock_page(env.vm, STATUS_URL, "Shipped, per the changelog.")
    env.vm.mock_llm(PER_SOURCE, '{"outcome": " yes ", "reasoning": "completely different words"}')
    assert env.vm.run_validator() is True


def test_disagrees_on_a_different_outcome(env, resolved):
    mock_page(env.vm, STATUS_URL, "Not shipped.")
    mock_verdict(env.vm, PER_SOURCE, "No")
    assert env.vm.run_validator() is False


def test_disagrees_when_the_validator_model_fails(env, resolved):
    mock_page(env.vm, STATUS_URL, "Shipped.")
    env.vm.mock_llm(PER_SOURCE, "no json here")
    assert env.vm.run_validator() is False


def test_transient_leader_and_transient_validator_agree(env, resolved):
    mock_page(env.vm, STATUS_URL, "")
    assert env.vm.run_validator(leader_error=RuntimeError("[TRANSIENT] could not render")) is True


def test_transient_leader_but_healthy_validator_disagrees(env, resolved):
    mock_page(env.vm, STATUS_URL, "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    assert env.vm.run_validator(leader_error=RuntimeError("[TRANSIENT] could not render")) is False


def test_llm_error_never_agrees(env, resolved):
    mock_page(env.vm, STATUS_URL, "Shipped.")
    env.vm.mock_llm(PER_SOURCE, "garbage")
    assert env.vm.run_validator(leader_error=RuntimeError("[LLM_ERROR] model reply had no outcome")) is False


def test_untagged_leader_error_disagrees(env, resolved):
    mock_page(env.vm, STATUS_URL, "")
    assert env.vm.run_validator(leader_error=RuntimeError("boom")) is False

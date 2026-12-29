"""Kind "web": construction, evidence modes, two-stage multi-source, verdicts."""

import json

import pytest

from conftest import AGGREGATE, BEFORE, PER_SOURCE, mock_page, mock_verdict

STATUS_URL = r"status\.example\.com/release"


def test_constructor_stores_market_and_defaults(env, deploy_web):
    oracle = deploy_web()
    state = oracle.get_dict()

    assert state["contract_version"] == "2.0.0"
    assert state["kind"] == "web"
    assert state["evidence_mode"] == "fixed_urls"
    assert state["resolution_urls"] == ["https://status.example.com/release"]
    assert state["data_source_domains"] == []
    assert state["earliest_resolution_date"] == state["resolution_date"] == "2026-05-01"
    assert state["resolution_mode"] == "not_before_date"
    assert state["resolve_policy"] == "owner"
    assert state["owner"].lower() == env.owner.as_hex.lower()
    assert state["status"] == "Active"
    assert state["outcome"] == ""
    assert state["outcome_code"] == 0
    assert state["attempts"] == []


def test_domain_mode_is_inferred_and_domains_normalized(deploy_web):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["https://www.ESPN.com/nba", "bbc.co.uk"])
    state = oracle.get_dict()
    assert state["evidence_mode"] == "domain_evidence_url"
    assert state["data_source_domains"] == ["espn.com", "bbc.co.uk"]


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"data_source_domains": ["example.com"]}, "Cannot provide both"),
        ({"potential_outcomes": ["Yes"]}, "At least two potential outcomes"),
        ({"potential_outcomes": ["Yes", "yes"]}, "must be unique"),
        ({"potential_outcomes": ["Yes", "UNDETERMINED"]}, "reserved"),
        ({"rules": []}, "At least one rule"),
        ({"title": ""}, "Missing required fields"),
        ({"resolution_date": "next tuesday"}, "ISO date"),
        ({"resolution_mode": "whenever"}, "Unsupported resolution mode"),
        ({"resolution_mode": "event_before_deadline"}, "requires no_event_outcome"),
        ({"no_event_outcome": "Maybe"}, "must be one of the potential outcomes"),
        ({"resolution_urls": ["ftp://example.com/x"]}, "http(s)"),
        ({"evidence_mode": "telepathy"}, "Unsupported evidence mode"),
        ({"resolve_policy": "whoever"}, "Unsupported resolve policy"),
        ({"resolve_policy": "allowlist"}, "at least one resolver"),
        ({"resolve_policy": "anyone_after_grace"}, "grace_seconds > 0"),
        ({"allow_admin_void": True}, "void_delay_seconds > 0"),
        ({"grace_seconds": -1}, "out of range"),
    ],
)
def test_constructor_rejects_bad_configuration(env, deploy_web, overrides, message):
    with env.vm.expect_revert(message):
        deploy_web(**overrides)


def test_fixed_url_resolves_and_validator_agrees(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Release 4.2 shipped on April 28.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")

    oracle.resolve_with_attempt("", "attempt-1")

    assert oracle.get_status() == "Resolved"
    assert oracle.get_outcome() == "Yes"
    assert oracle.get_outcome_code() == 1
    attempt = oracle.get_attempt(0)
    assert attempt["status"] == "resolved"
    assert attempt["source_url"] == "https://status.example.com/release"
    assert attempt["recorded_at"] == "2026-06-01T12:00:00Z"
    assert json.loads(oracle.get_dict()["analysis"])["outcome"] == "Yes"
    assert env.vm.run_validator() is True


def test_resolve_before_the_date_reverts(env, deploy_web):
    oracle = deploy_web()
    env.vm.warp(BEFORE)
    with env.vm.expect_revert("before the resolution date"):
        oracle.resolve("")
    assert oracle.get_attempt_count() == 0


def test_fixed_url_oracle_rejects_caller_evidence(env, deploy_web):
    oracle = deploy_web()
    with env.vm.expect_revert("uses fixed resolution URLs"):
        oracle.resolve("https://status.example.com/other")


def test_domain_evidence_accepts_allowed_subdomain(env, deploy_web):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["espn.com"])
    mock_page(env.vm, r"scores\.espn\.com", "Final: Lakers 101, Celtics 99")
    mock_verdict(env.vm, PER_SOURCE, "No")

    oracle.resolve("https://scores.espn.com/game/1")

    assert oracle.get_status() == "Resolved"
    assert oracle.get_outcome() == "No"
    assert oracle.get_outcome_code() == 2


@pytest.mark.parametrize(
    "evidence, message",
    [
        ("", "evidence_url is required"),
        ("https://notespn.com/game/1", "does not match an allowed domain"),
        ("https://espn.com.evil.io/game/1", "does not match an allowed domain"),
        ("javascript:alert(1)", "http(s) URL"),
    ],
)
def test_domain_evidence_rejects_bad_urls(env, deploy_web, evidence, message):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["espn.com"])
    with env.vm.expect_revert(message):
        oracle.resolve(evidence)
    assert oracle.get_attempt_count() == 0


def test_undetermined_keeps_the_oracle_active_and_retryable(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Release is still in QA.")
    mock_verdict(env.vm, PER_SOURCE, "UNDETERMINED")

    oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Active"
    assert oracle.get_outcome() == "UNDETERMINED"
    assert oracle.get_outcome_code() == 0
    assert oracle.get_attempt(0)["status"] == "undetermined"

    env.vm.clear_mocks()
    mock_page(env.vm, STATUS_URL, "Release shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt("", "a2")
    assert oracle.get_status() == "Resolved"
    assert oracle.get_attempt_count() == 2


def test_error_verdict_is_recorded_but_not_final(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Contradictory page.")
    mock_verdict(env.vm, PER_SOURCE, "ERROR")
    oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Error"
    assert oracle.get_outcome() == "ERROR"
    assert oracle.get_attempt(0)["status"] == "error"

    env.vm.clear_mocks()
    mock_page(env.vm, STATUS_URL, "Release shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt("", "a2")
    assert oracle.get_status() == "Resolved"


def test_outcome_outside_the_list_is_an_error(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "page")
    mock_verdict(env.vm, PER_SOURCE, "Probably")
    oracle.resolve("")
    assert oracle.get_status() == "Error"


def test_unusable_model_reply_reverts_as_llm_error(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "page")
    env.vm.mock_llm(PER_SOURCE, "I cannot answer that.")
    with env.vm.expect_revert("[LLM_ERROR]"):
        oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Active"
    assert oracle.get_attempt_count() == 0


def test_empty_render_fails_closed_as_transient(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "   ")
    with env.vm.expect_revert("[TRANSIENT]"):
        oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Active"
    assert oracle.get_attempt_count() == 0
    # The key was not consumed: the same attempt can be retried.
    env.vm.clear_mocks()
    mock_page(env.vm, STATUS_URL, "Release shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Resolved"


def test_multi_source_aggregates_and_skips_an_unreadable_source(env, deploy_web):
    oracle = deploy_web(
        resolution_urls=["https://a.example.com/r", "https://b.example.com/r", "https://c.example.com/r"]
    )
    mock_page(env.vm, r"a\.example\.com", "Shipped.")
    mock_page(env.vm, r"b\.example\.com", "")
    mock_page(env.vm, r"c\.example\.com", "Shipped as well.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    mock_verdict(env.vm, AGGREGATE, "Yes", relevant_sources=["https://a.example.com/r"])

    oracle.resolve("")

    assert oracle.get_status() == "Resolved"
    assert oracle.get_dict()["source_url"] == "https://a.example.com/r"
    aggregate_prompt = env.prompts[-1]
    assert "several sources" in aggregate_prompt
    assert "unavailable" in aggregate_prompt
    assert "https://b.example.com/r" in aggregate_prompt
    # Validators re-run the aggregation and must agree on the outcome.
    assert env.vm.run_validator() is True


def test_multi_source_reverts_transient_when_every_source_fails(env, deploy_web):
    oracle = deploy_web(resolution_urls=["https://a.example.com/r", "https://b.example.com/r"])
    mock_page(env.vm, r"example\.com", "")
    with env.vm.expect_revert("[TRANSIENT] no source could be read"):
        oracle.resolve("")
    assert oracle.get_attempt_count() == 0


def test_single_source_skips_the_aggregation_pass(env, deploy_web):
    oracle = deploy_web()
    mock_page(env.vm, STATUS_URL, "Shipped.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve("")
    assert len(env.prompts) == 1


def test_event_before_deadline_holds_the_no_event_outcome_until_the_deadline(env, deploy_web):
    oracle = deploy_web(
        resolution_mode="event_before_deadline",
        no_event_outcome="No",
        resolution_date="2026-12-31",
    )
    mock_page(env.vm, STATUS_URL, "Not shipped yet.")
    mock_verdict(env.vm, PER_SOURCE, "No")

    oracle.resolve_with_attempt("", "early")
    assert oracle.get_status() == "Active"
    assert oracle.get_outcome() == "UNDETERMINED"
    assert "held" in json.loads(oracle.get_attempt(0)["analysis"])

    env.vm.warp("2027-01-01T00:00:01Z")
    oracle.resolve_with_attempt("", "after-deadline")
    assert oracle.get_status() == "Resolved"
    assert oracle.get_outcome() == "No"


def test_event_before_deadline_resolves_the_event_early(env, deploy_web):
    oracle = deploy_web(
        resolution_mode="event_before_deadline",
        no_event_outcome="No",
        resolution_date="2026-12-31",
    )
    mock_page(env.vm, STATUS_URL, "Shipped today.")
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve("")
    assert oracle.get_status() == "Resolved"
    assert oracle.get_outcome() == "Yes"


def test_multi_outcome_market_resolves_to_the_canonical_outcome(env, deploy_web):
    outcomes = ["Team A", "Team B", "Team C", "Draw"]
    oracle = deploy_web(potential_outcomes=outcomes)
    mock_page(env.vm, STATUS_URL, "Team C won the final.")
    mock_verdict(env.vm, PER_SOURCE, "team c")

    oracle.resolve("")

    assert oracle.get_outcome() == "Team C"
    assert oracle.get_outcome_code() == 3
    assert oracle.get_dict()["potential_outcomes"] == outcomes


def _pdf(text: str) -> bytes:
    import zlib

    stream = zlib.compress(b"BT /F1 12 Tf 72 700 Td (" + text.encode("cp1252") + b") Tj ET")
    return (
        b"%PDF-1.4\n1 0 obj\n<< /Type /Page /Resources << /Font << /F1 2 0 R >> >> /Contents 3 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Font /Subtype /Type1 >>\nendobj\n"
        b"3 0 obj\n<< /Filter /FlateDecode /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream\nendobj\n"
    )


@pytest.fixture
def renders_empty(monkeypatch):
    """A browser shows a PDF as an empty page; the mock would return the file's bytes as text."""
    from gltest.direct import wasi_mock

    original = wasi_mock._handle_web_render
    monkeypatch.setattr(wasi_mock, "_handle_web_render", lambda vm, data: _blank(original(vm, data)))


def _blank(reply):
    if isinstance(reply, dict) and "text" in reply.get("ok", {}):
        return {"ok": {"text": ""}}
    return reply


def test_pdf_is_downloaded_and_read(env, deploy_web, renders_empty):
    oracle = deploy_web()
    env.vm.mock_web(STATUS_URL, {"status": 200, "body": _pdf("The release has shipped \\(final\\).")})
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Resolved"
    assert "The release has shipped (final)." in env.prompts[0]


def test_pdf_without_text_fails_closed(env, deploy_web, renders_empty):
    oracle = deploy_web()
    env.vm.mock_web(STATUS_URL, {"status": 200, "body": b"%PDF-1.4\nscanned"})
    with env.vm.expect_revert("no source could be read"):
        oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Active"

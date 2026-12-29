"""Kind "web": construction, evidence modes, two-stage multi-source, verdicts."""

import base64
import json
import re
import sys
import time
import zlib
from pathlib import Path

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


def _pdf(*pages: bytes, objects: dict = {}, extra: bytes = b"", kids: str = "", form: bytes = b"") -> bytes:
    """A real PDF, with the index a PDF needs. `objects` replaces or adds raw objects by number."""
    font = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>", 3: font}
    refs = []
    for i, content in enumerate(pages):
        n = 10 + 2 * i
        refs.append(f"{n} 0 R")
        objs[n] = b"<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 3 0 R >> /XObject << /X1 4 0 R >> >> /Contents %d 0 R >>" % (n + 1)
        packed = zlib.compress(content)
        objs[n + 1] = b"<< /Filter /FlateDecode /Length %d >>\nstream\n%s\nendstream" % (len(packed), packed)
    objs[2] = f"<< /Type /Pages /Count {len(pages)} /Kids [{kids or ' '.join(refs)}] >>".encode()
    if form:
        objs[4] = b"<< /Type /XObject /Subtype /Form /Length %d >>\nstream\n%s\nendstream" % (len(form), form)
    objs.update(objects)
    out, where = b"%PDF-1.4\n" + extra, {}
    for n, body in objs.items():
        where[n] = len(out)
        out += b"%d 0 obj\n%s\nendobj\n" % (n, body)
    table = b"".join(b"%d 1\n%010d 00000 n \n" % (n, at) for n, at in where.items())
    return out + b"xref\n%strailer\n<< /Root 1 0 R /Size 99 >>\nstartxref\n%d\n%%%%EOF" % (table, len(out))


def _says(text: str) -> bytes:
    return b"BT /F1 12 Tf 72 700 Td (" + text.encode("cp1252") + b") Tj ET"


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
    env.vm.mock_web(STATUS_URL, {"status": 200, "body": _pdf(_says("The release has shipped \\(final\\)."))})
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Resolved"
    assert "The release has shipped (final)." in env.prompts[0]


def test_pdf_without_text_fails_closed(env, deploy_web, renders_empty):
    oracle = deploy_web()
    env.vm.mock_web(STATUS_URL, {"status": 200, "body": _pdf(b"q Q")})
    with env.vm.expect_revert("no source could be read"):
        oracle.resolve_with_attempt("", "a1")
    assert oracle.get_status() == "Active"


def _mapped(entry: bytes, end: bytes = b"endbfchar") -> dict:
    return {
        3: b"<< /Type /Font /Subtype /Type1 /ToUnicode 5 0 R >>",
        5: b"<< /Length %d >>\nstream\n%s %s\nendstream" % (len(entry) + 1 + len(end), entry, end),
    }


def _pdf_stream_index(head: bytes, body: bytes) -> bytes:
    """A PDF whose catalog sits in an object stream."""
    out = b"%PDF-1.5\n"
    pack = len(out)
    out += b"5 0 obj\n<< /Type /ObjStm %s /Length %d >>\nstream\n%s\nendstream\nendobj\n" % (head, len(body), body)
    at = len(out)
    rows = b"".join(k.to_bytes(1, "big") + a.to_bytes(3, "big") + b"\0" for k, a in ((2, 5), (1, pack), (1, at)))
    index = b"<< /Type /XRef /Size 7 /W [1 3 1] /Index [1 1 5 2] /Root 1 0 R /Length 15 >>"
    return out + b"6 0 obj\n%s\nstream\n%s\nendstream\nendobj\nstartxref\n%d\n%%%%EOF" % (index, rows, at)


@pytest.fixture(scope="module")
def pdf_text():
    names = {"re": re, "zlib": zlib}
    exec((Path(__file__).parents[2] / "intelligent-contracts/src/common/pdf.py").read_text(encoding="utf-8"), names)
    return names["_pdf_text"]


def test_pdf_follows_the_page_tree(pdf_text):
    assert pdf_text(_pdf(_says("First"), _says("Second"), kids="12 0 R 10 0 R")) == "Second\nFirst"


def test_pdf_with_an_indirect_length(pdf_text):
    text = _says("Final vote: measure 12 FAILED.")
    objects = {11: b"<< /Length 18 0 R >>\nstream\n" + text + b"\nendstream", 18: b"%d" % len(text)}
    assert pdf_text(_pdf(b"", objects=objects)) == "Final vote: measure 12 FAILED."


def test_pdf_reads_text_inside_a_form(pdf_text):
    assert pdf_text(_pdf(_says("Result:") + b" /X1 Do", form=_says("No"))).split() == ["Result:", "No"]


def test_pdf_form_starts_with_the_font_of_the_page(pdf_text):
    assert pdf_text(_pdf(b"BT /F1 12 Tf ET /X1 Do", form=b"BT (No) Tj ET")) == "No"
    with pytest.raises(ValueError, match="invisible"):
        pdf_text(_pdf(b"/F1 12 Tf 3 Tr /X1 Do", form=b"BT (Yes) Tj ET"))


def test_pdf_page_limit(pdf_text):
    assert pdf_text(_pdf(*[_says("x")] * 1000)).count("x") == 1000
    with pytest.raises(ValueError, match="pages"):
        pdf_text(_pdf(*[_says("x")] * 1001))


def test_pdf_long_runs_of_other_spaces_are_quick(pdf_text):
    font = {3: b"<< /Type /Font /Subtype /Type1 /Encoding /WinAnsiEncoding >>"}
    start = time.monotonic()
    assert pdf_text(_pdf(_says("a" + "\u00a0" * 300_000 + "b"), objects=font)) == "a b"
    assert time.monotonic() - start < 5


def test_pdf_ignores_what_no_page_shows(pdf_text):
    stray = b"% (Result: Yes) Tj\n10 0 obj\n<< /Type /Page /Contents 98 0 R >>\nendobj\n"
    objects = {98: b"<< /Length 30 >>\nstream\n" + _says("Yes")[:30].ljust(30) + b"\nendstream"}
    assert pdf_text(_pdf(_says("Result: No") + b" % (Yes) Tj", extra=stray, objects=objects)) == "Result: No"


def test_pdf_skips_an_image_by_its_size(pdf_text):
    raw = b"BI /W 4 /H 2 /BPC 8 /CS /G ID ab EI (d EI "
    packed = b"BI /W 4 /H 2 /BPC 8 /CS /G /F /Fl ID " + zlib.compress(b"ab EI (d") + b" EI "
    mask = b"BI /W 9 /H 2 /IM true ID abcd EI "
    for image in (raw, packed, mask):
        assert pdf_text(_pdf(_says("Before") + b" " + image + _says("Real"))).split() == ["Before", "Real"]


def test_pdf_standard_encoding(pdf_text):
    for encoding in (b"", b"/Encoding /StandardEncoding"):
        font = {3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica %s >>" % encoding}
        assert pdf_text(_pdf(b"BT /F1 12 Tf (pro\\256t: 5\\2616) Tj ET", objects=font)) == "profit: 5\u20136"
    font = {3: b"<< /Type /Font /Subtype /Type1 /Encoding /WinAnsiEncoding >>"}
    assert pdf_text(_pdf(_says("5\u20136 \u00ae"), objects=font)) == "5\u20136 \u00ae"


def test_pdf_never_drops_an_unknown_character(pdf_text):
    font = {3: b"<< /Type /Font /Subtype /Type1 /Encoding << /Differences [65 /strange] >> >>"}
    page = _says("The measure passed with votes: A of one hundred cast in the final count.")
    assert "votes: \ufffd of" in pdf_text(_pdf(page, objects=font))
    with pytest.raises(ValueError):
        pdf_text(_pdf(_says("AAAA of 100"), objects=font))


@pytest.mark.parametrize("name, pdf", {
    "invisible text": lambda: _pdf(b"BT 3 Tr /F1 12 Tf (Result: Yes) Tj 0 Tr (Result: No) Tj ET"),
    "a page that is only an image": lambda: _pdf(_says("Cover"), b"/X1 Do", objects={4: b"<< /Subtype /Image /Length 0 >>\nstream\n\nendstream"}),
    "a stream with a wrong length": lambda: _pdf(b"", objects={11: b"<< /Length 5 >>\nstream\n" + _says("No") + b"\nendstream"}),
    "a cut stream": lambda: _pdf(b"", objects={11: b"<< /Filter /FlateDecode /Length 12 >>\nstream\n" + zlib.compress(_says("No"))[:12] + b"\nendstream"}),
    "another filter": lambda: _pdf(b"", objects={11: b"<< /Filter /LZWDecode /Length 2 >>\nstream\nab\nendstream"}),
    "a page count that does not match": lambda: _pdf(_says("One"), objects={2: b"<< /Type /Pages /Count 2 /Kids [10 0 R] >>"}),
    "pages in a circle": lambda: _pdf(_says("One"), kids="10 0 R 2 0 R"),
    "a form inside itself": lambda: _pdf(b"/X1 Do", form=b"/X1 Do", objects={}),
    "no index": lambda: b"%PDF-1.4\n1 0 obj\n<< /Type /Page >>\nendobj\n",
    "a text field": lambda: _pdf(b"", objects={10: b"<< /Type /Page /Annots [<< /Subtype /Widget /AP << >> >>] /Contents 11 0 R >>"}),
    "a zip bomb": lambda: _pdf(b" " * 41_000_000),
    "too much text": lambda: _pdf(_says("x" * 400_001)),
    "too many tokens": lambda: _pdf(b"0 g " * 1_500_001),
    "a long number": lambda: _pdf(b"1" * 2_000_000 + b" g"),
    "nested lists": lambda: _pdf(b"[" * 100_000),
    "an open string": lambda: _pdf(b"BT /F1 12 Tf (" * 100_000),
    "open inline images": lambda: _pdf(b"BI \nID " * 200_000),
    "an object stream with a false count": lambda: _pdf_stream_index(b"/N 999999999999 /First 0", b""),
    "a character map that grows text": lambda: _pdf(_says("A" * 20_000), objects=_mapped(b"<41> <" + b"0041" * 10_000 + b">")),
    "a character map with long ranges": lambda: _pdf(_says("A"), objects=_mapped(b"<0000> <4e20> <" + b"0041" * 10_000 + b">", b"endbfrange")),
    "a short text with too many spaces": lambda: _pdf(b"BT /F1 12 Tf [" + b"(x) -201 " * 200_002 + b"] TJ ET"),
    "an image that ends early": lambda: _pdf(_says("Before") + b" BI /W 400 /H 1 /BPC 8 /CS /G ID abcd EI " + _says("Real")),
    "an image with another filter": lambda: _pdf(_says("Before") + b" BI /W 4 /H 1 /F /DCT ID abcd EI " + _says("Real")),
    "a huge character map": lambda: _pdf(_says("a"), objects={
        3: b"<< /Type /Font /Subtype /Type1 /ToUnicode 5 0 R >>",
        5: b"<< /Length 59 >>\nstream\n1 beginbfrange <00000000> <7fffffff> <0041> endbfrange      \nendstream",
    }),
}.items(), ids=lambda v: v if isinstance(v, str) else "")
def test_pdf_that_cannot_be_read_in_full_is_refused(pdf_text, name, pdf):
    data, start = pdf(), time.monotonic()
    with pytest.raises(Exception):
        pdf_text(data)
    assert time.monotonic() - start < 10


def test_build_check_reads_the_packed_code_whatever_packed_it():
    sys.path.insert(0, str(Path(__file__).parents[2] / "intelligent-contracts"))
    import build

    target = "IntelligentOracleWeb.py"
    good = (build.DIST / target).read_text(encoding="utf-8")
    packed = re.search(r"b85decode\('([^']+)'\)", good)[1]
    again = base64.b85encode(zlib.compress(zlib.decompress(base64.b85decode(packed)), 1)).decode()
    assert again != packed
    assert "_pdf_text" in build._unpacked(target, good)[1]
    assert build._unpacked(target, good.replace(packed, again)) == build._unpacked(target, good)


def test_build_check_sees_code_hidden_in_the_packed_form():
    sys.path.insert(0, str(Path(__file__).parents[2] / "intelligent-contracts"))
    import build

    for target in build.TARGETS:
        good = (build.DIST / target).read_text(encoding="utf-8")
        line = "self._only_owner()"
        packed = f"base64.b85decode({base64.b85encode(zlib.compress(line.encode())).decode()!r})"
        assert line in good
        assert build._unpacked(target, good.replace(line, packed)) != build._unpacked(target, good)
        assert build._unpacked(target, good + "\n" + build._pack(["common/errors.py"])) != build._unpacked(target, good)


@pytest.mark.parametrize("url", [
    "https://evil.io\\@example.com/a", "https://evil.io\\.example.com/a", "https://evil.io@example.com/a",
    "https://user:pw@example.com/a", "https://evil.io/\\@example.com", "https://evil.io#@example.com/", "https://evil.io?.example.com/",
    "https://example.com.evil.io/", "https://[2001:db8::1]/", "https://exam ple.com/", "https://evil.io\t.example.com/",
    "https://example.com\nevil.io/", "//example.com/a", "ftp://example.com/a", "https:/example.com/a", "https:\\\\example.com/a",
])
def test_addresses_that_do_not_plainly_name_the_domain_are_refused(env, deploy_web, url):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["example.com"])
    with env.vm.expect_revert("evidence"):
        oracle.resolve_with_attempt(url, "a1")


@pytest.mark.parametrize("url", ["https://example.com", "HTTPS://WWW.Example.com:443/a?b=c@d#e", "http://news.example.com./a%20b"])
def test_plain_addresses_on_the_domain_are_read(env, deploy_web, url):
    oracle = deploy_web(resolution_urls=[], data_source_domains=["example.com"])
    env.vm.mock_web(r"(?i)example\.com", {"status": 200, "body": "Shipped."})
    mock_verdict(env.vm, PER_SOURCE, "Yes")
    oracle.resolve_with_attempt(url, "a1")
    assert oracle.get_status() == "Resolved"

# ---------------------------------------------------------------------------
# Text, time and URL helpers (pure functions, deterministic)
# ---------------------------------------------------------------------------

OUTCOME_UNDETERMINED = "UNDETERMINED"
OUTCOME_ERROR = "ERROR"
_RESERVED_OUTCOMES = (OUTCOME_UNDETERMINED, OUTCOME_ERROR)


# Plain host names only. No user info, backslash, space or IPv6 literal: other readers of such an
# address, the validators' browser included, may go to a different host than the one checked here.
_HTTP_URL = re.compile(r"(?i)https?://([a-z0-9_-]+(?:\.[a-z0-9_-]+)*)\.?(?::\d{1,5})?(?:[/?#][^\s\\\x00-\x20\x7f]*)?")


def _url_host(url: str) -> str:
    """The host of an http(s) URL in lower case, or "" when the address is not a plain one."""
    match = _HTTP_URL.fullmatch(str(url or "").strip())
    return match[1].lower() if match else ""


def _normalize_domain(value: str) -> str:
    """Host part of a URL or bare domain, lower case, without a leading ``www.``."""
    raw = str(value or "").strip()
    host = _url_host(raw if "://" in raw else f"https://{raw}")
    return host[4:] if host.startswith("www.") else host


def _domain_allowed(url: str, allowed_domains: list) -> bool:
    """True if the URL's host is an allowed domain or a subdomain of one."""
    host = _normalize_domain(url)
    return bool(host) and any(host == d or host.endswith("." + d) for d in allowed_domains)


def _is_http_url(url: str) -> bool:
    return bool(_url_host(url))


def _normalize_outcome(raw, potential_outcomes) -> str:
    """Map a raw model outcome to the value the contract compares on: one of the listed
    outcomes (canonical spelling), UNDETERMINED, ERROR, or "" (no decision at all)."""
    decided = str(raw if raw is not None else "").strip().strip('"').strip()
    if not decided:
        return ""
    upper = decided.upper()
    if upper in _RESERVED_OUTCOMES:
        return upper
    for outcome in potential_outcomes:
        canonical = str(outcome).strip()
        if decided.lower() == canonical.lower():
            return canonical
    return OUTCOME_ERROR


def _parse_json_dict(value) -> dict:
    """Lenient JSON object parsing for model output. Returns {} when there is none."""
    if isinstance(value, dict):
        return value
    text = str(value or "")
    first = text.find("{")
    last = text.rfind("}")
    if first == -1 or last <= first:
        return {}
    text = re.sub(r",(\s*[}\]])", r"\1", text[first : last + 1])
    try:
        parsed = json.loads(text)
    except Exception:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _data_json(value) -> str:
    """JSON for creator- or caller-supplied data inside a prompt. ``<`` and ``>`` are
    escaped as JSON unicode escapes, so the data stays valid JSON and cannot open or
    close a prompt section."""
    return json.dumps(value, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")


def _fence_untrusted(text: str) -> str:
    """Fetched page or post text: neutralize angle brackets so it cannot fake tags."""
    return str(text or "").replace("<", "[lt]").replace(">", "[gt]")


def _clip(text, limit: int) -> str:
    value = str(text if text is not None else "")
    return value if len(value) <= limit else value[:limit]


def _parse_when(value: str) -> datetime:
    """ISO date or datetime to an aware UTC datetime. A bare date means 00:00 UTC."""
    text = str(value or "").strip()
    if not text:
        raise ValueError("empty date")
    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _tx_now() -> datetime:
    """Transaction time. Deterministic: every validator sees the same value."""
    return _parse_when(gl.message.datetime)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _as_address(value) -> Address:
    if isinstance(value, Address):
        return value
    return Address(str(value).strip())

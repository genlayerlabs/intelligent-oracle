# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

# GENERATED FILE. Do not edit by hand: change intelligent-contracts/src/ and run
# `python3 intelligent-contracts/build.py`.
#
# Runner: py-genlayer kzybg95x… is the Python runner shipped in GenVM v0.6.0-rc17, the
# GenVM that GenLayer node v0.6.1 runs on Bradbury Phase 3 and Clarke.

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlparse

import genlayer as gl
from genlayer.storage import DynArray, TreeMap
from genlayer.types import Address, u32, u64


# ===== src/common/errors.py =====

# ---------------------------------------------------------------------------
# Error taxonomy (see intelligent-contracts/VERDICTS_AND_ERRORS.md)
#
# Every revert message starts with one of these tags. The tag tells validators how to
# compare a failing leader with their own run, and tells callers whether to retry:
#
#   [EXPECTED]   business rule (bad input, wrong caller, wrong time). Deterministic:
#                validators agree only on the exact same message. Do not retry as is.
#   [EXTERNAL]   the outside world answered, but unusably (e.g. HTTP 4xx). Deterministic:
#                exact match required. Retry only with different evidence.
#   [TRANSIENT]  network failure, empty render, 5xx, proxy not ready. Validators agree if
#                they also hit a transient error. The oracle stays as it was: retry later.
#   [LLM_ERROR]  the model returned nothing usable. Validators always disagree, which
#                rotates the leader. Never recorded as a verdict.
# ---------------------------------------------------------------------------

ERROR_EXPECTED = "[EXPECTED]"
ERROR_EXTERNAL = "[EXTERNAL]"
ERROR_TRANSIENT = "[TRANSIENT]"
ERROR_LLM = "[LLM_ERROR]"


def _fail(tag: str, message: str):
    raise gl.vm.UserError(f"{tag} {message}")


def _error_text(err) -> str:
    """Message of a gl.vm.UserError (``.data``), a VMError (``.message``) or anything else."""
    data = getattr(err, "data", None)
    if isinstance(data, str):
        return data
    message = getattr(err, "message", None)
    if isinstance(message, str):
        return message
    return str(err)


def _is_retryable_source_error(err) -> bool:
    text = _error_text(err)
    return text.startswith(ERROR_TRANSIENT) or text.startswith(ERROR_EXTERNAL)


# ===== src/common/text.py =====

# ---------------------------------------------------------------------------
# Text, time and URL helpers (pure functions, deterministic)
# ---------------------------------------------------------------------------

OUTCOME_UNDETERMINED = "UNDETERMINED"
OUTCOME_ERROR = "ERROR"
_RESERVED_OUTCOMES = (OUTCOME_UNDETERMINED, OUTCOME_ERROR)


def _normalize_domain(value: str) -> str:
    """Host part of a URL or bare domain, lower case, without a leading ``www.``."""
    raw = str(value or "").strip().lower()
    if not raw:
        return ""
    candidate = raw if re.match(r"^[a-z][a-z0-9+\-.]*://", raw) else f"https://{raw}"
    parsed = urlparse(candidate)
    host = parsed.netloc or parsed.path.split("/")[0]
    host = host.split("@")[-1].split(":")[0].rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    return host


def _domain_allowed(url: str, allowed_domains: list) -> bool:
    """True if the URL's host is an allowed domain or a subdomain of one."""
    host = _normalize_domain(url)
    if not host:
        return False
    for domain in allowed_domains:
        if host == domain or host.endswith("." + domain):
            return True
    return False


def _is_http_url(url: str) -> bool:
    parsed = urlparse(str(url or "").strip())
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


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


# ===== src/common/validation.py =====

# ---------------------------------------------------------------------------
# Creation-time validation shared by every oracle kind and by the factory
#
# The factory runs the same checks before it emits the deploy, so a bad market fails in
# the create transaction instead of leaving a dead address in the registry.
# ---------------------------------------------------------------------------

MODE_NOT_BEFORE_DATE = "not_before_date"
MODE_EVENT_BEFORE_DEADLINE = "event_before_deadline"
_RESOLUTION_MODES = (MODE_NOT_BEFORE_DATE, MODE_EVENT_BEFORE_DEADLINE)

POLICY_OWNER = "owner"
POLICY_ALLOWLIST = "allowlist"
POLICY_ANYONE = "anyone"
POLICY_ANYONE_AFTER_GRACE = "anyone_after_grace"
_RESOLVE_POLICIES = (POLICY_OWNER, POLICY_ALLOWLIST, POLICY_ANYONE, POLICY_ANYONE_AFTER_GRACE)

MAX_OUTCOMES = 64
MAX_RULES = 50
MAX_RESOLVERS = 50
MAX_TEXT = 4000
MAX_ID = 200
MAX_SECONDS = 10 * 365 * 24 * 3600


def _require(condition, message: str) -> None:
    if not condition:
        _fail(ERROR_EXPECTED, message)


def _as_seconds(value, name: str) -> int:
    _require(isinstance(value, int) and not isinstance(value, bool), f"{name} must be an integer.")
    _require(0 <= value <= MAX_SECONDS, f"{name} is out of range.")
    return int(value)


def _validate_common_params(p: dict) -> dict:
    """Validate and normalize the parameters every kind shares. Returns normalized values."""
    market_id = str(p.get("prediction_market_id") or "").strip()
    title = str(p.get("title") or "").strip()
    description = str(p.get("description") or "").strip()
    _require(market_id and title and description, "Missing required fields.")
    _require(len(market_id) <= MAX_ID, "prediction_market_id is too long.")
    _require(len(title) <= MAX_TEXT and len(description) <= MAX_TEXT, "title or description is too long.")

    raw_outcomes = p.get("potential_outcomes") or []
    _require(isinstance(raw_outcomes, list), "potential_outcomes must be a list.")
    outcomes = [str(o).strip() for o in raw_outcomes]
    _require(len(outcomes) >= 2, "At least two potential outcomes are required.")
    _require(len(outcomes) <= MAX_OUTCOMES, "Too many potential outcomes.")
    _require(all(outcomes), "Potential outcomes must not be empty.")
    _require(
        len(set(o.lower() for o in outcomes)) == len(outcomes),
        "Potential outcomes must be unique.",
    )
    _require(
        not any(o.upper() in _RESERVED_OUTCOMES for o in outcomes),
        "UNDETERMINED and ERROR are reserved and cannot be outcomes.",
    )

    raw_rules = p.get("rules") or []
    _require(isinstance(raw_rules, list), "rules must be a list.")
    rules = [str(r).strip() for r in raw_rules if str(r).strip()]
    _require(len(rules) >= 1, "At least one rule is required.")
    _require(len(rules) <= MAX_RULES, "Too many rules.")
    _require(all(len(r) <= MAX_TEXT for r in rules), "A rule is too long.")

    resolution_date = str(p.get("resolution_date") or "").strip()
    _require(resolution_date, "Missing required fields.")
    try:
        _parse_when(resolution_date)
    except Exception:
        _fail(ERROR_EXPECTED, "resolution_date must be an ISO date or datetime.")

    resolution_mode = str(p.get("resolution_mode") or MODE_NOT_BEFORE_DATE)
    _require(resolution_mode in _RESOLUTION_MODES, "Unsupported resolution mode.")

    no_event_outcome = str(p.get("no_event_outcome") or "").strip()
    if no_event_outcome:
        matches = [o for o in outcomes if o.lower() == no_event_outcome.lower()]
        _require(matches, "no_event_outcome must be one of the potential outcomes.")
        no_event_outcome = matches[0]

    policy = str(p.get("resolve_policy") or POLICY_OWNER)
    _require(policy in _RESOLVE_POLICIES, "Unsupported resolve policy.")
    raw_resolvers = p.get("resolvers") or []
    _require(isinstance(raw_resolvers, list), "resolvers must be a list.")
    _require(len(raw_resolvers) <= MAX_RESOLVERS, "Too many resolvers.")
    resolvers = []
    for item in raw_resolvers:
        try:
            resolvers.append(_as_address(item))
        except Exception:
            _fail(ERROR_EXPECTED, "resolvers must be addresses.")
    if policy == POLICY_ALLOWLIST:
        _require(len(resolvers) > 0, "allowlist policy requires at least one resolver.")
    grace_seconds = _as_seconds(p.get("grace_seconds", 0), "grace_seconds")
    if policy == POLICY_ANYONE_AFTER_GRACE:
        _require(grace_seconds > 0, "anyone_after_grace policy requires grace_seconds > 0.")

    allow_admin_void = p.get("allow_admin_void", False)
    _require(isinstance(allow_admin_void, bool), "allow_admin_void must be a boolean.")
    void_delay_seconds = _as_seconds(p.get("void_delay_seconds", 0), "void_delay_seconds")
    if allow_admin_void:
        _require(void_delay_seconds > 0, "allow_admin_void requires void_delay_seconds > 0.")
    refund_after_seconds = _as_seconds(p.get("refund_after_seconds", 0), "refund_after_seconds")

    return {
        "prediction_market_id": market_id,
        "title": title,
        "description": description,
        "potential_outcomes": outcomes,
        "rules": rules,
        "resolution_date": resolution_date,
        "resolution_mode": resolution_mode,
        "no_event_outcome": no_event_outcome,
        "resolve_policy": policy,
        "resolvers": resolvers,
        "grace_seconds": grace_seconds,
        "allow_admin_void": allow_admin_void,
        "void_delay_seconds": void_delay_seconds,
        "refund_after_seconds": refund_after_seconds,
    }


# ===== src/factory.py =====

# ---------------------------------------------------------------------------
# IntelligentOracleFactory: oracle templates by kind + registry
#
# The factory stores one oracle source per kind ("web", "tweet_proxy", ...). The factory
# owner can add a kind or replace a kind's source without redeploying the factory; an
# oracle that is already deployed never changes. create_oracle(kind, params) deploys the
# kind's source with params as constructor keyword arguments and the caller as owner,
# on="finalized", and records the predicted address in the registry.
# ---------------------------------------------------------------------------

_KIND_NAME_RE = r"^[a-z][a-z0-9_]{0,31}$"
_RESERVED_PARAMS = ("owner",)


class IntelligentOracleFactory(gl.contract.Contract):
    owner: Address
    kind_codes: TreeMap[str, str]
    kind_names: DynArray[str]
    contract_addresses: DynArray[str]
    oracle_kinds: DynArray[str]
    oracle_owners: DynArray[str]
    oracle_market_ids: DynArray[str]

    def __init__(self, kinds: dict[str, str] = {}):
        # Kinds may also be added later with add_kind. Testnet transactions carry at most
        # ~64 KB of payload, so a deploy script adds them one per transaction.
        _require(isinstance(kinds, dict), "kinds must be a dict of kind name to source.")
        self.owner = gl.message.sender_address
        for kind in sorted(kinds.keys()):
            self._store_kind(kind, kinds[kind])

    def _store_kind(self, kind: str, code: str) -> None:
        name = str(kind or "")
        _require(re.match(_KIND_NAME_RE, name), "Invalid kind name.")
        source = str(code or "")
        _require('"Depends"' in source[:2000], "Kind code must start with a pinned runner header.")
        _require("class IntelligentOracle(" in source, "Kind code must define IntelligentOracle.")
        if self.kind_codes.get(name) is None:
            self.kind_names.append(name)
        self.kind_codes[name] = source

    def _only_owner(self) -> None:
        if gl.message.sender_address != self.owner:
            _fail(ERROR_EXPECTED, "unauthorized")

    # ---- kinds (factory owner) ------------------------------------------------------

    @gl.public.write
    def add_kind(self, kind: str, code: str) -> None:
        self._only_owner()
        _require(self.kind_codes.get(str(kind or "")) is None, "Kind already exists.")
        self._store_kind(kind, code)

    @gl.public.write
    def set_kind(self, kind: str, code: str) -> None:
        """Replace a kind's source. Affects only oracles created afterwards."""
        self._only_owner()
        _require(self.kind_codes.get(str(kind or "")) is not None, "Unknown kind.")
        self._store_kind(kind, code)

    @gl.public.write
    def transfer_ownership(self, new_owner: str) -> None:
        self._only_owner()
        try:
            self.owner = _as_address(new_owner)
        except Exception:
            _fail(ERROR_EXPECTED, "new_owner must be an address.")

    # ---- create -----------------------------------------------------------------------

    @gl.public.write
    def create_oracle(self, kind: str, params: dict) -> str:
        """Deploy an oracle of ``kind``. ``params`` are the kind's constructor keyword
        arguments (see CONTRACT_API.md). The caller becomes the oracle owner. Returns the
        oracle address; the deploy itself runs once this transaction is finalized."""
        code = self.kind_codes.get(str(kind or ""))
        _require(code is not None, "Unknown kind.")
        _require(isinstance(params, dict), "params must be a dict.")
        for key in _RESERVED_PARAMS:
            _require(key not in params, f"params must not set {key}; the caller is the owner.")
        _validate_common_params(params)

        kwargs = dict(params)
        caller = gl.message.sender_address
        kwargs["owner"] = caller
        return self._deploy(str(kind), code, kwargs, caller, str(params.get("prediction_market_id") or ""))

    @gl.public.write
    def create_new_prediction_market(
        self,
        prediction_market_id: str,
        title: str,
        description: str,
        potential_outcomes: list[str],
        rules: list[str],
        data_source_domains: list[str],
        resolution_urls: list[str],
        earliest_resolution_date: str,
    ) -> str:
        """v1-compatible entry point: a "web" oracle that anyone may resolve, as in v1."""
        params = {
            "prediction_market_id": prediction_market_id,
            "title": title,
            "description": description,
            "potential_outcomes": potential_outcomes,
            "rules": rules,
            "data_source_domains": data_source_domains,
            "resolution_urls": resolution_urls,
            "resolution_date": earliest_resolution_date,
            "resolve_policy": POLICY_ANYONE,
        }
        return self.create_oracle("web", params)

    def _deploy(self, kind: str, code: str, kwargs: dict, caller, market_id: str) -> str:
        salt = len(self.contract_addresses) + 1
        address = gl.contract.deploy(
            code=code.encode("utf-8"),
            kwargs=kwargs,
            salted=gl.contract.Salted(salt),
            on="finalized",
        )
        address_hex = address.as_hex
        self.contract_addresses.append(address_hex)
        self.oracle_kinds.append(kind)
        self.oracle_owners.append(caller.as_hex)
        self.oracle_market_ids.append(market_id)
        return address_hex

    # ---- views --------------------------------------------------------------------------

    @gl.public.view
    def get_owner(self) -> str:
        return self.owner.as_hex

    @gl.public.view
    def get_kinds(self) -> list[str]:
        return list(self.kind_names)

    @gl.public.view
    def get_kind_code(self, kind: str) -> str:
        code = self.kind_codes.get(str(kind or ""))
        _require(code is not None, "Unknown kind.")
        return code

    @gl.public.view
    def get_contract_addresses(self) -> list[str]:
        return list(self.contract_addresses)

    @gl.public.view
    def get_oracle_count(self) -> int:
        return len(self.contract_addresses)

    @gl.public.view
    def get_oracle(self, index: int) -> dict:
        _require(0 <= index < len(self.contract_addresses), "oracle index out of range.")
        return {
            "address": self.contract_addresses[index],
            "kind": self.oracle_kinds[index],
            "owner": self.oracle_owners[index],
            "prediction_market_id": self.oracle_market_ids[index],
        }

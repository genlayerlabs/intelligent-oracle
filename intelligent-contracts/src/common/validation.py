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

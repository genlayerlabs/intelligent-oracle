# ---------------------------------------------------------------------------
# OracleBase: everything an oracle kind shares
#
# Storage, the resolve policy, the attempt log with idempotent attempt keys, verdict
# handling, admin void, refund-window expiry and the views. A kind subclasses it together
# with gl.contract.Contract and only adds its own evidence handling (_resolve_evidence)
# and its own fields (_kind_dict). GenVM reads storage fields with typing.get_type_hints
# and public methods with inspect.getmembers, so both come through the mixin.
# ---------------------------------------------------------------------------

CONTRACT_VERSION = "2.0.0"

STATUS_ACTIVE = "Active"
STATUS_ERROR = "Error"
STATUS_RESOLVED = "Resolved"
STATUS_VOID = "Void"
_FINAL_STATUSES = (STATUS_RESOLVED, STATUS_VOID)

# get_outcome_code(): 0 = no final outcome yet, 1..N = index of the outcome + 1,
# OUTCOME_CODE_VOID = final with no winner (void / refund).
OUTCOME_CODE_PENDING = 0
OUTCOME_CODE_VOID = 2**128 - 1

MAX_ATTEMPT_KEY = 200
MAX_EVIDENCE_URL = 2048
MAX_VOID_REASON = 500


@gl.storage.allow
@dataclass
class Attempt:
    attempt_key: str
    evidence_url: str
    source_url: str
    outcome: str
    status: str  # resolved | undetermined | error
    analysis: str
    evidence_text: str
    recorded_at: str
    caller: str


class OracleBase:
    contract_version: str
    kind: str
    prediction_market_id: str
    title: str
    description: str
    potential_outcomes: DynArray[str]
    rules: DynArray[str]
    resolution_date: str
    resolution_mode: str
    no_event_outcome: str
    owner: Address
    creator: Address
    resolve_policy: str
    resolvers: DynArray[Address]
    grace_seconds: u64
    allow_admin_void: bool
    void_delay_seconds: u64
    refund_after_seconds: u64
    status: str
    outcome: str
    analysis: str
    source_url: str
    evidence_text: str
    resolved_at: str
    void_kind: str
    void_reason: str
    void_announced_at: str
    void_executable_at: str
    attempts: DynArray[Attempt]
    attempt_index: TreeMap[str, u32]
    admin_log: DynArray[str]

    # Kinds set this to True when, in event_before_deadline mode, a verdict equal to
    # no_event_outcome before the deadline means "not yet" rather than a final answer.
    _HOLD_NO_EVENT_BEFORE_DEADLINE = False

    # ---- construction -------------------------------------------------------------

    def _init_common(self, kind: str, params: dict, owner) -> None:
        v = _validate_common_params(params)
        _require(owner is not None and str(owner).strip() != "", "owner is required.")
        try:
            owner_address = _as_address(owner)
        except Exception:
            _fail(ERROR_EXPECTED, "owner must be an address.")
        self.contract_version = CONTRACT_VERSION
        self.kind = kind
        self.prediction_market_id = v["prediction_market_id"]
        self.title = v["title"]
        self.description = v["description"]
        for outcome in v["potential_outcomes"]:
            self.potential_outcomes.append(outcome)
        for rule in v["rules"]:
            self.rules.append(rule)
        self.resolution_date = v["resolution_date"]
        self.resolution_mode = v["resolution_mode"]
        self.no_event_outcome = v["no_event_outcome"]
        self.owner = owner_address
        self.creator = gl.message.sender_address
        self.resolve_policy = v["resolve_policy"]
        for resolver in v["resolvers"]:
            self.resolvers.append(resolver)
        self.grace_seconds = u64(v["grace_seconds"])
        self.allow_admin_void = v["allow_admin_void"]
        self.void_delay_seconds = u64(v["void_delay_seconds"])
        self.refund_after_seconds = u64(v["refund_after_seconds"])
        self.status = STATUS_ACTIVE
        self.outcome = ""
        self.analysis = ""
        self.source_url = ""
        self.evidence_text = ""
        self.resolved_at = ""
        self.void_kind = ""
        self.void_reason = ""
        self.void_announced_at = ""
        self.void_executable_at = ""

    # ---- hooks a kind implements ----------------------------------------------------

    def _resolve_evidence(self, evidence_url: str, attempt_key: str, now: datetime) -> None:
        raise NotImplementedError()

    def _kind_dict(self) -> dict:
        return {}

    # ---- access and time ------------------------------------------------------------

    def _resolution_at(self) -> datetime:
        return _parse_when(self.resolution_date)

    def _is_resolver(self, sender) -> bool:
        for resolver in self.resolvers:
            if resolver == sender:
                return True
        return False

    def _only_owner(self) -> None:
        if gl.message.sender_address != self.owner:
            _fail(ERROR_EXPECTED, "unauthorized")

    def _check_can_resolve(self, now: datetime) -> None:
        sender = gl.message.sender_address
        if sender == self.owner:
            return
        policy = self.resolve_policy
        if policy == POLICY_ANYONE:
            return
        if policy in (POLICY_ALLOWLIST, POLICY_ANYONE_AFTER_GRACE) and self._is_resolver(sender):
            return
        if policy == POLICY_ANYONE_AFTER_GRACE:
            opens_at = self._resolution_at() + timedelta(seconds=int(self.grace_seconds))
            if now >= opens_at:
                return
        _fail(ERROR_EXPECTED, "unauthorized")

    def _require_not_final(self) -> None:
        _require(self.status not in _FINAL_STATUSES, "Oracle is already final.")

    # ---- resolution -----------------------------------------------------------------

    @gl.public.write
    def resolve(self, evidence_url: str = "") -> None:
        """Resolve with an automatic attempt key. Prefer resolve_with_attempt."""
        self._resolve_entry(evidence_url, "")

    @gl.public.write
    def resolve_with_attempt(self, evidence_url: str, attempt_key: str) -> None:
        """Resolve once per attempt_key. Repeating a recorded key with the same
        evidence_url is a no-op; with a different evidence_url it reverts."""
        self._resolve_entry(evidence_url, attempt_key)

    def _resolve_entry(self, evidence_url, attempt_key) -> None:
        evidence_url = str(evidence_url or "").strip()
        _require(len(evidence_url) <= MAX_EVIDENCE_URL, "evidence_url is too long.")
        now = _tx_now()
        self._check_can_resolve(now)

        key = self._normalize_attempt_key(attempt_key)
        existing = self.attempt_index.get(key)
        if existing is not None:
            if self.attempts[int(existing)].evidence_url == evidence_url:
                return
            _fail(ERROR_EXPECTED, "attempt_key already used for different evidence.")

        self._require_not_final()
        if self.resolution_mode == MODE_NOT_BEFORE_DATE and now < self._resolution_at():
            _fail(ERROR_EXPECTED, "Cannot resolve before the resolution date.")
        self._resolve_evidence(evidence_url, key, now)

    def _normalize_attempt_key(self, attempt_key) -> str:
        key = str(attempt_key or "").strip()
        if not key:
            return f"auto:{len(self.attempts) + 1}"
        _require(len(key) <= MAX_ATTEMPT_KEY, "attempt_key is too long.")
        _require(not key.startswith("auto:"), "attempt_key prefix auto: is reserved.")
        return key

    def _apply_verdict(
        self,
        result: dict,
        attempt_key: str,
        evidence_url: str,
        source_url: str,
        evidence_text: str,
        now: datetime,
    ) -> None:
        outcomes = list(self.potential_outcomes)
        decided = _normalize_outcome((result or {}).get("outcome"), outcomes)
        analysis = dict(result or {})

        if (
            self._HOLD_NO_EVENT_BEFORE_DEADLINE
            and self.resolution_mode == MODE_EVENT_BEFORE_DEADLINE
            and self.no_event_outcome
            and decided == self.no_event_outcome
            and now < self._resolution_at()
        ):
            analysis["held"] = "no_event_outcome before the deadline is held as UNDETERMINED"
            decided = OUTCOME_UNDETERMINED

        self.analysis = json.dumps(analysis, ensure_ascii=False)
        self.source_url = source_url
        self.evidence_text = evidence_text

        if decided == OUTCOME_UNDETERMINED:
            self.outcome = OUTCOME_UNDETERMINED
            self.status = STATUS_ACTIVE
            attempt_status = "undetermined"
        elif decided in outcomes:
            self.outcome = decided
            self.status = STATUS_RESOLVED
            self.resolved_at = _iso(now)
            attempt_status = "resolved"
        else:
            self.outcome = OUTCOME_ERROR
            self.status = STATUS_ERROR
            attempt_status = "error"

        self.attempt_index[attempt_key] = u32(len(self.attempts))
        self.attempts.append(
            Attempt(
                attempt_key=attempt_key,
                evidence_url=evidence_url,
                source_url=source_url,
                outcome=self.outcome,
                status=attempt_status,
                analysis=self.analysis,
                evidence_text=evidence_text,
                recorded_at=_iso(now),
                caller=gl.message.sender_address.as_hex,
            )
        )

    # ---- void and expiry --------------------------------------------------------------

    def _log_admin(self, action: str, reason: str, now: datetime) -> None:
        self.admin_log.append(
            json.dumps(
                {
                    "action": action,
                    "reason": reason,
                    "at": _iso(now),
                    "by": gl.message.sender_address.as_hex,
                },
                ensure_ascii=False,
            )
        )

    @gl.public.write
    def announce_void(self, reason: str) -> None:
        """Owner only, and only if the oracle was created with allow_admin_void. Starts the
        delay; execute_void can run once it has passed. A void never picks a winner."""
        self._only_owner()
        _require(self.allow_admin_void, "Admin void is not enabled for this oracle.")
        self._require_not_final()
        _require(not self.void_announced_at, "A void is already announced.")
        text = str(reason or "").strip()
        _require(text, "A void reason is required.")
        _require(len(text) <= MAX_VOID_REASON, "The void reason is too long.")
        now = _tx_now()
        self.void_reason = text
        self.void_announced_at = _iso(now)
        self.void_executable_at = _iso(now + timedelta(seconds=int(self.void_delay_seconds)))
        self._log_admin("void_announced", text, now)

    @gl.public.write
    def cancel_void(self) -> None:
        self._only_owner()
        self._require_not_final()
        _require(self.void_announced_at, "No void is announced.")
        now = _tx_now()
        reason = self.void_reason
        self.void_reason = ""
        self.void_announced_at = ""
        self.void_executable_at = ""
        self._log_admin("void_cancelled", reason, now)

    @gl.public.write
    def execute_void(self) -> None:
        self._only_owner()
        _require(self.allow_admin_void, "Admin void is not enabled for this oracle.")
        self._require_not_final()
        _require(self.void_announced_at, "No void is announced.")
        now = _tx_now()
        _require(now >= _parse_when(self.void_executable_at), "The void delay has not passed.")
        self._finalize_void("admin", self.void_reason, now)
        self._log_admin("void_executed", self.void_reason, now)

    @gl.public.write
    def expire(self) -> None:
        """Anyone. If the oracle was created with refund_after_seconds > 0 and has no final
        outcome by resolution_date + refund_after_seconds, it becomes Void (refund)."""
        _require(int(self.refund_after_seconds) > 0, "This oracle has no refund window.")
        self._require_not_final()
        now = _tx_now()
        deadline = self._resolution_at() + timedelta(seconds=int(self.refund_after_seconds))
        _require(now >= deadline, "The refund window has not elapsed.")
        reason = "No final outcome before the refund window elapsed."
        self._finalize_void("expired", reason, now)
        self._log_admin("expired", reason, now)

    def _finalize_void(self, void_kind: str, reason: str, now: datetime) -> None:
        self.status = STATUS_VOID
        self.outcome = OUTCOME_UNDETERMINED
        self.void_kind = void_kind
        self.void_reason = reason
        self.resolved_at = _iso(now)

    # ---- views ----------------------------------------------------------------------

    @gl.public.view
    def get_status(self) -> str:
        return self.status

    @gl.public.view
    def get_outcome(self) -> str:
        return self.outcome

    @gl.public.view
    def get_outcome_code(self) -> int:
        """0 pending, 1..N = index of the final outcome + 1, 2**128 - 1 = void / refund."""
        if self.status == STATUS_VOID:
            return OUTCOME_CODE_VOID
        if self.status == STATUS_RESOLVED:
            outcomes = list(self.potential_outcomes)
            if self.outcome in outcomes:
                return outcomes.index(self.outcome) + 1
        return OUTCOME_CODE_PENDING

    @gl.public.view
    def get_attempt_count(self) -> int:
        return len(self.attempts)

    @gl.public.view
    def get_attempt(self, index: int) -> dict:
        _require(0 <= index < len(self.attempts), "attempt index out of range.")
        return self._attempt_dict(index)

    def _attempt_dict(self, index: int) -> dict:
        a = self.attempts[index]
        return {
            "attempt_key": a.attempt_key,
            "evidence_url": a.evidence_url,
            "source_url": a.source_url,
            "outcome": a.outcome,
            "status": a.status,
            "analysis": a.analysis,
            "evidence_text": a.evidence_text,
            "recorded_at": a.recorded_at,
            "caller": a.caller,
        }

    @gl.public.view
    def get_dict(self) -> dict:
        data = {
            "contract_version": self.contract_version,
            "kind": self.kind,
            "prediction_market_id": self.prediction_market_id,
            "title": self.title,
            "description": self.description,
            "potential_outcomes": list(self.potential_outcomes),
            "rules": list(self.rules),
            "data_source_domains": [],
            "resolution_urls": [],
            "resolution_date": self.resolution_date,
            "earliest_resolution_date": self.resolution_date,
            "resolution_mode": self.resolution_mode,
            "no_event_outcome": self.no_event_outcome,
            "owner": self.owner.as_hex,
            "creator": self.creator.as_hex,
            "resolve_policy": self.resolve_policy,
            "resolvers": [r.as_hex for r in self.resolvers],
            "grace_seconds": int(self.grace_seconds),
            "allow_admin_void": self.allow_admin_void,
            "void_delay_seconds": int(self.void_delay_seconds),
            "refund_after_seconds": int(self.refund_after_seconds),
            "status": self.status,
            "outcome": self.outcome,
            "outcome_code": self.get_outcome_code(),
            "analysis": self.analysis,
            "source_url": self.source_url,
            "evidence_text": self.evidence_text,
            "resolved_at": self.resolved_at,
            "void_kind": self.void_kind,
            "void_reason": self.void_reason,
            "void_announced_at": self.void_announced_at,
            "void_executable_at": self.void_executable_at,
            "admin_log": [json.loads(entry) for entry in self.admin_log],
            "attempt_count": len(self.attempts),
            "attempts": [self._attempt_dict(i) for i in range(len(self.attempts))],
        }
        data.update(self._kind_dict())
        return data

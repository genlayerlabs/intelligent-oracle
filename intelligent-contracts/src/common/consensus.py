# ---------------------------------------------------------------------------
# Consensus: leader/validator pair on the normalized outcome
#
# Replaces eq_principle.prompt_comparative. Each validator re-runs the same task (fetch +
# model) on its own and agrees only if its normalized outcome equals the leader's. The
# reasoning text may differ; the decision may not. Leader errors go through the error
# taxonomy in errors.py.
# ---------------------------------------------------------------------------


def _validator_agrees_with_leader_error(leader_error, leader_fn) -> bool:
    if not isinstance(leader_error, gl.vm.UserError):
        return False  # VM error (out of memory, timeout, ...): disagree and rotate
    leader_msg = _error_text(leader_error)
    try:
        leader_fn()
        return False  # leader failed but this validator succeeded: disagree
    except gl.vm.UserError as exc:
        mine = _error_text(exc)
        if mine.startswith(ERROR_EXPECTED) or mine.startswith(ERROR_EXTERNAL):
            return mine == leader_msg
        if mine.startswith(ERROR_TRANSIENT) and leader_msg.startswith(ERROR_TRANSIENT):
            return True
        return False  # [LLM_ERROR] or untagged: always disagree
    except Exception:
        return False


def _outcome_validator(leader_fn):
    """Validator for ``gl.vm.run_nondet(leader_fn, _outcome_validator(leader_fn))``.
    ``leader_fn`` returns a dict with an ``outcome`` key. Call sites pass a locally defined
    function so genvm-lint can see the nondet block."""

    def validator_fn(leaders_res) -> bool:
        if not isinstance(leaders_res, gl.vm.Return):
            return _validator_agrees_with_leader_error(leaders_res, leader_fn)
        try:
            mine = leader_fn()
        except Exception:
            return False  # leader succeeded, validator failed: disagree
        leader_outcome = str((leaders_res.calldata or {}).get("outcome") or "")
        return leader_outcome != "" and leader_outcome == str(mine.get("outcome") or "")

    return validator_fn


def _ask_model(prompt: str, potential_outcomes: list, extra_keys: tuple = ()) -> dict:
    """Ask the model for a JSON verdict. Runs inside a nondet block.

    Returns {"outcome": <normalized>, "reasoning": str, ...extra_keys}. Raises
    [LLM_ERROR] when the reply has no usable outcome, so a bad reply rotates the leader
    instead of being stored as a verdict.
    """
    try:
        raw = gl.nondet.exec_prompt(prompt, response_format="json")
    except gl.vm.UserError:
        raise
    except Exception:
        _fail(ERROR_LLM, "model reply was not valid JSON")
    reply = _parse_json_dict(raw)
    outcome = _normalize_outcome(reply.get("outcome"), potential_outcomes)
    if outcome == "":
        _fail(ERROR_LLM, "model reply had no outcome")
    result = {
        "outcome": outcome,
        "reasoning": _clip(reply.get("reasoning") or "", 2000),
    }
    for key in extra_keys:
        value = reply.get(key)
        if isinstance(value, list):
            result[key] = [_clip(item, 500) for item in value[:20]]
        else:
            result[key] = _clip(value or "", 2000)
    return result

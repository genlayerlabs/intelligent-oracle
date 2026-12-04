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

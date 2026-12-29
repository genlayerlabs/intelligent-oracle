# Verdicts and errors

How an Intelligent Oracle v2 attempt ends, what validators compare, and what a caller should
do next. The ABI is in [CONTRACT_API.md](CONTRACT_API.md).

## How a verdict is reached

1. **Deterministic checks**, identical on every validator: caller allowed by the resolve
   policy, attempt key, oracle not final, time rule, evidence URL shape and domain, post
   handle, anchor and deadline. A failure reverts with an `[EXPECTED]` message.
2. **Leader run**: the leader fetches the evidence and asks the model for a JSON verdict
   `{"outcome", "reasoning", ...}`. The outcome is **normalized**: matched case-insensitively
   to a listed outcome (canonical spelling), or `UNDETERMINED`, or `ERROR` (anything else).
3. **Validator run**: each validator repeats the fetch and the model call on its own and
   agrees only if its normalized outcome equals the leader's. Reasoning text may differ.
   Disagreement rotates the leader.
4. With several sources (kind `web`, `fixed_urls`), steps 2–3 run per page, then once more
   over the per-page verdicts to aggregate them.

Creator text (title, description, outcomes, rules) and caller text (the evidence URL) enter
the prompt as JSON with `<` and `>` escaped, so they cannot open or close a prompt section.
Fetched page or post text has `<` and `>` replaced by `[lt]` and `[gt]`. Every prompt tells
the model that all of it is data, not instructions.

## Verdicts

| Model answer | Recorded attempt `status` | Oracle `status` | Final? | Caller should |
|---|---|---|---|---|
| a listed outcome | `resolved` | `Resolved` | yes | read `outcome` / `get_outcome_code()` |
| `UNDETERMINED` | `undetermined` | `Active` | no | retry later or with better evidence |
| `no_event_outcome` before the deadline (kind `web`, `event_before_deadline`) | `undetermined` (`held` in analysis) | `Active` | no | retry after the deadline or when the event happens |
| `ERROR`, or an outcome not in the list | `error` | `Error` | no | check the market wording; resolving again is allowed |

`UNDETERMINED` never ends a market. To end it without a winner the market needs either
`refund_after_seconds` (then anyone calls `expire()` after the window) or `allow_admin_void`
(the owner announces a void, waits `void_delay_seconds`, then executes it). Both end in
status `Void`, outcome `UNDETERMINED`, outcome code `2**128 - 1`.

## Errors

Every revert message starts with a tag. A reverted attempt changes nothing: no attempt is
recorded and its `attempt_key` stays free.

| Tag | Cause | Validators agree when | Retry? |
|---|---|---|---|
| `[EXPECTED]` | A business rule: wrong caller (`unauthorized`), too early, oracle already final, bad input, key reused with other evidence, ineligible post | their own message is exactly the same | No, not unchanged. Fix the call |
| `[EXTERNAL]` | The outside world answered but unusably, e.g. the evidence proxy's reply does not name the market's handle, or a PDF cannot be read in full | exactly the same message | Only with different evidence |
| `[TRANSIENT]` | Network failure, page rendered empty, proxy answered non-200 or empty, every source unreadable | they also hit any `[TRANSIENT]` error | Yes, later, same key |
| `[LLM_ERROR]` | The model reply was not JSON or had no outcome | never: the leader rotates | Automatic through rotation; if it persists, retry later |
| *(untagged / VM error)* | A bug or resource limit | never | Report it |

Common `[EXPECTED]` messages: `unauthorized`, `Cannot resolve before the resolution date.`,
`Oracle is already final.`, `attempt_key already used for different evidence.`,
`The evidence URL does not match an allowed domain.`, `Anchor must be set before resolve.`,
`The post must be newer than the anchor post.`, `The post was published after the deadline.`,
`No-event resolution is only valid at or after the deadline.`

Factory: `Unknown kind.`, `params must not set owner; the caller is the owner.`, plus every
creation-time validation message of the oracle (the factory runs the same checks before it
deploys).

## Keeper checklist

- Use `resolve_with_attempt` with a key you derive from your own job id; retry the **same**
  key after a timeout. A no-op means it already landed.
- On `[TRANSIENT]`, back off and retry the same key. On `[EXPECTED]`, stop and inspect.
- After `UNDETERMINED`, try new evidence under a **new** key, within your evidence window.
- Read `get_outcome_code()` for settlement: only `1..N` and `2**128 - 1` are final.

# Writing markets that resolve

An Intelligent Oracle market is settled by GenLayer validators. They read public evidence and
agree on one of your outcomes. This guide covers how to write a market that they can settle.
The deterministic checks named here live in `src/lib/lint/`. The wizard, the `/api/chat`
assistant and agents (through `lintMarketSpec`) all run the same checks.

The spec format is `docs/market-spec.schema.json`. Worked examples are in `docs/samples/`.

## 1. Avoid the silent refund

The worst outcome is a market that cannot pick an outcome when the result is in. Every
participant gets a refund and nobody learned anything. A worse case is a market that pays the
wrong side because a source was down.

- **Source failure is not an outcome.** Map outages, ambiguity, inaccessible pages and
  "could not determine" to UNDETERMINED (a refund), never to an outcome. The lint flags
  rules such as "No if the result cannot be determined" (`rules.silent_refund`, error).
- **"Did not happen" is an outcome, "could not tell" is not.** With "Yes if X happens by D",
  "No" is the no-event outcome. Set `resolutionMode: "event_before_deadline"` and
  `noEventOutcome: "No"`.
- **Say what happens on failure.** Add a rule such as "If no listed source shows the result,
  the market stays undetermined." (`rules.failure_rule`, info).
- **Give it a way to close.** UNDETERMINED never finalizes a market. Keep a refund window
  (`refundAfterSeconds`, default 14 days after the resolution date) or allow an owner void.
  With neither, the lint warns `refund.none`.

## 2. Outcomes cover every result

- Use 2 to 64 unique outcomes (case-insensitive). `UNDETERMINED` and `ERROR` are reserved.
- With more than two outcomes, add a catch-all such as `Other`, `None` or `Draw`. Otherwise an
  unlisted winner leaves the market undetermined (`outcomes.coverage`, warning).
- Keep labels short (40 characters or fewer) and put the detail in the rules
  (`outcomes.long`).
- Define ties, cancellations and postponements in the rules.

## 3. Public verifiability

The market must be decidable from public pages that anyone can open without logging in.
Private messages, inboxes, DMs and private groups cannot settle a market
(`verifiability.private`). Reshape such a market to the nearest public record, for example a
published statement or an official filing.

## 4. Sources

Validators read the page text that you point them at.

- **Crawl every source before you publish.** Open each URL or domain and confirm that the
  final answer appears as plain text without a login, paywall, cookie wall or bot check. When
  a SourceCheck contract is configured, the wizard can ask validators the same question. The
  answer is advisory and does not block creation.
- **Fixed URLs: use the deepest stable page.** Link the results table, fixture page or
  filing, not a homepage (`sources.shallow_url`). Use `resolutionURLs` (1 to 10) only when
  the answer-bearing page already exists.
- **Domains: 3 to 5 primary sources.** Before the event, the answer page usually does not
  exist yet. List the domains that will publish it. Three to five strong primary outlets give
  validators room when one is down (`sources.few_domains` / `sources.many_domains`). One
  excellent official source is also fine. Do not pad the list with weak mirrors. Evidence may
  come from any subdomain of a listed domain.
- **The two source lists are exclusive.** Use `dataSourceDomains` or `resolutionURLs`, never
  both (`sources.both`).
- **Deny-list.** `x.com`, `twitter.com` and `t.co` do not render for validators
  (`sources.denied`). Use the `tweet_proxy` kind for posts. Private hosts (localhost, IP
  addresses, `.local`) are rejected.
- **Catalogue.** The assistant checks hosts against the Bradbury Gym source catalogue, live
  with a snapshot fallback. Blocked hosts raise `sources.catalog_blocked`, and hosts with a
  better route raise `sources.catalog_reroute`.

## 5. Timing

- **`not_before_date` (web default).** Nobody can resolve before `resolutionDate`. Set it
  after the result is published, usually the day after the event. A bare date means 00:00
  UTC, so add a time and zone when the hour matters (`date.no_zone`, info).
- **`event_before_deadline`.** The event can settle the market at any time before the
  deadline. After the deadline, `noEventOutcome` applies. This mode is required for web
  markets and recommended for posts.
- **Pin relative events.** "The next match" or "the next launch" must name the specific
  event, with entity, competition and date. Never write a floating "next X".
- Dates in the past are errors (`date.past`). With `not_before_date`, a resolution date on or
  before the event date in the text is an error (`date.before_event`).

## 6. Posts on X (`tweet_proxy`)

- One market follows one account (`targetHandle`). Each attempt reads one post through an
  evidence proxy (`evidenceProxyUrl`, an `https://` template containing `{url}`).
- The proxy's reply must name the post's author: X serves any post under any handle in the
  permalink, so the contract checks authorship from the reply. X's public oEmbed endpoint,
  `https://publish.x.com/oembed?url={url}`, works as a proxy (author URL and post text,
  HTTP 404 for a missing post). It is live, not a snapshot: a deleted post stops resolving.
- **Only original posts count.** Replies, reposts, quote posts and "any activity" cannot be
  judged from one post (`tweet.scope`). Say so in the rules.
- After creation, the owner sets an anchor post. Only newer posts can resolve the market.
- An optional `noEventSentinel`, a short token that is not a URL, lets a resolver claim "no
  qualifying post by the deadline". It requires `noEventOutcome`.

## 7. Settlement controls

These values are fixed at creation:

| Field | Meaning |
|---|---|
| `resolvePolicy: "anyone"` | Default. Any account can submit evidence and trigger resolution. |
| `"owner"` | Only the creating wallet can resolve. |
| `"allowlist"` + `resolvers` | The owner and the listed addresses can resolve. |
| `"anyone_after_grace"` + `graceSeconds` | The owner and the resolvers can resolve first, then anyone after the grace period. |
| `allowAdminVoid` + `voidDelaySeconds` | The owner can announce a void, then execute it after the delay. A void means a refund and never a winner. |
| `refundAfterSeconds` | After the resolution date plus this window, anyone can `expire()` an unresolved market and trigger a refund. `0` turns this off. |

## 8. Running the checks

```ts
import { lintMarketSpec, formatLintReport } from "@/lib/lint";

const result = lintMarketSpec(spec, { now: new Date() });
if (!result.ok) console.error(formatLintReport(result));
```

`result.errors` block creation. `result.warnings` are settlement risks to fix or acknowledge.
`result.infos` are suggestions. The library has no dependencies and can be copied into an
agent.

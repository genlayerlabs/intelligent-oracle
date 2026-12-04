"use client";

import {
  AlertCircle,
  AtSign,
  CalendarDays,
  Info,
  Plus,
  SearchCheck,
  ShieldCheck,
  Split,
  Trash2,
  TriangleAlert,
} from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import type { LintIssue } from "@/lib/lint";
import { cn } from "@/lib/utils";

// Draft panel fields added for the v2 contracts: kind, outcome list (2–64), timing and mode,
// tweet parameters, settlement (resolve policy, owner void, refund window), the lint panel and
// the advisory SourceCheck panel. Shared shells live here too.

export function FieldShell({
  children,
  error,
  hint,
  icon,
  label,
}: {
  children: React.ReactNode;
  error?: string;
  hint?: string;
  icon: React.ReactNode;
  label: string;
}) {
  return (
    <section
      className={cn(
        "space-y-2.5 rounded-md border bg-white/70 px-4 py-3.5 transition-colors",
        error ? "border-destructive/40" : "border-black/10",
      )}
    >
      <div className="flex items-center gap-2">
        <span className={cn("brand-icon-frame size-8 shrink-0", error ? "border-destructive/30 text-destructive" : "")}>{icon}</span>
        <h4 className="text-sm font-semibold text-black">{label}</h4>
      </div>
      {hint ? <p className="text-xs text-black/50">{hint}</p> : null}
      {children}
      {error ? (
        <p className="flex items-start gap-1.5 text-xs text-destructive">
          <AlertCircle className="mt-0.5 size-3.5 shrink-0" aria-hidden />
          <span>{error}</span>
        </p>
      ) : null}
    </section>
  );
}

export function FieldSkeleton({ height = "h-9", width = "w-full" }: { height?: string; width?: string }) {
  return <div className={`${height} ${width} animate-pulse rounded-md bg-black/10 `} aria-hidden />;
}

export function shouldShowSkeleton(value: unknown, isGenerating: boolean) {
  if (!isGenerating) return false;
  if (typeof value === "string") return value.length === 0;
  if (Array.isArray(value)) return value.length === 0;
  return value === undefined || value === null;
}

export function Segmented<T extends string>({
  disabled,
  onChange,
  options,
  value,
}: {
  disabled?: boolean;
  onChange: (value: T) => void;
  options: { label: string; value: T }[];
  value: T;
}) {
  return (
    <div className="inline-flex flex-wrap rounded-md border border-black/10 bg-white/70 p-0.5 text-xs">
      {options.map((option) => (
        <button
          key={option.value}
          className={`rounded-sm px-3 py-1 transition-colors ${value === option.value ? "bg-black text-white" : "text-black/55 hover:text-black"}`}
          disabled={disabled}
          onClick={() => onChange(option.value)}
          type="button"
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}

const selectClassName =
  "h-9 w-full rounded-md border border-black/15 bg-white/70 px-3 text-sm text-black outline-none focus:ring-2 focus:ring-[color:var(--brand-lavender)]/30 disabled:opacity-50";

// ── Outcomes ─────────────────────────────────────────────────────────────────

export function OutcomesListField({
  disabled,
  error,
  isGenerating,
  onBlur,
  onChange,
  value,
}: {
  disabled: boolean;
  error?: string;
  isGenerating: boolean;
  onBlur: () => void;
  onChange: (value: string[]) => void;
  value?: string[];
}) {
  const outcomes = value && value.length > 0 ? value : ["", ""];
  const showSkeleton = shouldShowSkeleton(value, isGenerating);

  function update(index: number, next: string) {
    const updated = outcomes.slice();
    updated[index] = next;
    onChange(updated);
  }

  return (
    <FieldShell
      error={error}
      hint={'2 to 64 mutually exclusive outcomes that cover every real result. With more than two, add a catch-all such as "Other".'}
      icon={<Split className="size-4" aria-hidden />}
      label="Outcomes"
    >
      {showSkeleton ? (
        <div className="grid grid-cols-2 gap-2">
          <FieldSkeleton />
          <FieldSkeleton />
        </div>
      ) : (
        <div onBlur={onBlur}>
          <ul className="grid gap-2 sm:grid-cols-2">
            {outcomes.map((outcome, index) => (
              <li className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-1" key={index}>
                <Input
                  aria-invalid={error ? true : undefined}
                  aria-label={`Outcome ${index + 1}`}
                  disabled={disabled}
                  onChange={(event) => update(index, event.currentTarget.value)}
                  placeholder={index === 0 ? "Yes" : index === 1 ? "No" : `Outcome ${index + 1}`}
                  value={outcome}
                />
                <Button
                  aria-label={`Remove outcome ${index + 1}`}
                  disabled={disabled || outcomes.length <= 2}
                  onClick={() => onChange(outcomes.filter((_, i) => i !== index))}
                  size="icon"
                  type="button"
                  variant="ghost"
                >
                  <Trash2 className="size-4" aria-hidden />
                </Button>
              </li>
            ))}
          </ul>
          <Button
            disabled={disabled || outcomes.length >= 64}
            onClick={() => onChange([...outcomes, ""])}
            size="sm"
            type="button"
            variant="outline"
            className="mt-2 border-black/15 bg-transparent text-black hover:bg-black hover:text-white"
          >
            <Plus className="size-4" aria-hidden />
            Add outcome
          </Button>
        </div>
      )}
    </FieldShell>
  );
}

// ── Timing ───────────────────────────────────────────────────────────────────

export function TimingField({
  disabled,
  error,
  isGenerating,
  kind,
  mode,
  noEventError,
  noEventOutcome,
  onBlur,
  onDateChange,
  onModeChange,
  onNoEventChange,
  outcomes,
  value,
}: {
  disabled: boolean;
  error?: string;
  isGenerating: boolean;
  kind: string;
  mode: string;
  noEventError?: string;
  noEventOutcome?: string;
  onBlur: () => void;
  onDateChange: (value: string) => void;
  onModeChange: (value: "not_before_date" | "event_before_deadline") => void;
  onNoEventChange: (value: string) => void;
  outcomes: string[];
  value?: string;
}) {
  const showSkeleton = shouldShowSkeleton(value, isGenerating);
  const deadline = mode === "event_before_deadline";
  return (
    <FieldShell
      error={error ?? noEventError}
      hint={
        deadline
          ? "The event can settle the market any time before this deadline. After it, the no-event outcome applies."
          : "Nobody can resolve before this moment. A bare date means 00:00 UTC; add a time like 2027-07-21T22:00:00Z when the hour matters."
      }
      icon={<CalendarDays className="size-4" aria-hidden />}
      label={deadline ? "Deadline" : "Resolution date"}
    >
      <Segmented
        disabled={disabled}
        onChange={onModeChange}
        options={[
          { label: "Not before date", value: "not_before_date" },
          { label: "Event before deadline", value: "event_before_deadline" },
        ]}
        value={deadline ? "event_before_deadline" : "not_before_date"}
      />
      {showSkeleton ? (
        <FieldSkeleton />
      ) : (
        <Input
          aria-invalid={error ? true : undefined}
          aria-label={deadline ? "Deadline" : "Resolution date"}
          disabled={disabled}
          onBlur={onBlur}
          onChange={(event) => onDateChange(event.currentTarget.value)}
          placeholder="YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ"
          type="text"
          value={value ?? ""}
        />
      )}
      {deadline || kind === "tweet_proxy" ? (
        <label className="grid gap-1 text-xs text-black/60">
          No-event outcome {kind === "web" && deadline ? "(required)" : "(recommended)"}
          <select
            aria-label="No-event outcome"
            className={selectClassName}
            disabled={disabled}
            onBlur={onBlur}
            onChange={(event) => onNoEventChange(event.currentTarget.value)}
            value={noEventOutcome ?? ""}
          >
            <option value="">None</option>
            {outcomes.filter((o) => o.trim()).map((outcome) => (
              <option key={outcome} value={outcome}>{outcome}</option>
            ))}
          </select>
        </label>
      ) : null}
    </FieldShell>
  );
}

// ── Tweet parameters ─────────────────────────────────────────────────────────

export function TweetField({
  disabled,
  errors,
  handle,
  onBlur,
  onChange,
  proxyUrl,
  sentinel,
}: {
  disabled: boolean;
  errors: { targetHandle?: string; evidenceProxyUrl?: string; noEventSentinel?: string };
  handle?: string;
  onBlur: (field: "targetHandle" | "evidenceProxyUrl" | "noEventSentinel") => void;
  onChange: (field: "targetHandle" | "evidenceProxyUrl" | "noEventSentinel", value: string) => void;
  proxyUrl?: string;
  sentinel?: string;
}) {
  return (
    <FieldShell
      error={errors.targetHandle ?? errors.evidenceProxyUrl ?? errors.noEventSentinel}
      hint="Resolves from one original post by this account, read through an evidence proxy (an immutable public snapshot service), because X pages do not render for validators."
      icon={<AtSign className="size-4" aria-hidden />}
      label="Post on X"
    >
      <label className="grid gap-1 text-xs text-black/60">
        Account handle
        <Input aria-label="Account handle" disabled={disabled} onBlur={() => onBlur("targetHandle")} onChange={(e) => onChange("targetHandle", e.currentTarget.value)} placeholder="@handle" value={handle ?? ""} />
      </label>
      <label className="grid gap-1 text-xs text-black/60">
        Evidence proxy URL template
        <Input aria-label="Evidence proxy URL template" disabled={disabled} onBlur={() => onBlur("evidenceProxyUrl")} onChange={(e) => onChange("evidenceProxyUrl", e.currentTarget.value)} placeholder="https://proxy.example/api/post?url={url}" value={proxyUrl ?? ""} />
      </label>
      <label className="grid gap-1 text-xs text-black/60">
        No-event sentinel (optional)
        <Input aria-label="No-event sentinel" disabled={disabled} onBlur={() => onBlur("noEventSentinel")} onChange={(e) => onChange("noEventSentinel", e.currentTarget.value)} placeholder="no-qualifying-post" value={sentinel ?? ""} />
      </label>
      <p className="text-xs text-black/45">The owner sets an anchor post after creation; only newer posts can resolve the market.</p>
    </FieldShell>
  );
}

// ── Settlement: policy, void, refund ─────────────────────────────────────────

const DAY = 86400;
const HOUR = 3600;

function toUnit(seconds: number | undefined, unit: number) {
  return seconds ? String(Math.round((seconds / unit) * 100) / 100) : "";
}

function fromUnit(value: string, unit: number) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? Math.round(n * unit) : 0;
}

export interface SettlementValue {
  resolvePolicy?: string;
  resolvers?: string[];
  graceSeconds?: number;
  allowAdminVoid?: boolean;
  voidDelaySeconds?: number;
  refundAfterSeconds?: number;
}

export function SettlementField({
  disabled,
  error,
  onBlur,
  onChange,
  value,
}: {
  disabled: boolean;
  error?: string;
  onBlur: () => void;
  onChange: (patch: Partial<SettlementValue>) => void;
  value: SettlementValue;
}) {
  const policy = value.resolvePolicy ?? "anyone";
  const resolvers = value.resolvers ?? [];
  const needsResolvers = policy === "allowlist" || policy === "anyone_after_grace";
  return (
    <FieldShell
      error={error}
      hint="Fixed at creation. UNDETERMINED never ends a market: give it a refund window or an owner void so it can close without a winner."
      icon={<ShieldCheck className="size-4" aria-hidden />}
      label="Settlement"
    >
      <div onBlur={onBlur} className="space-y-3">
        <label className="grid gap-1 text-xs text-black/60">
          Who can resolve
          <select aria-label="Who can resolve" className={selectClassName} disabled={disabled} onChange={(e) => onChange({ resolvePolicy: e.currentTarget.value })} value={policy}>
            <option value="anyone">Anyone</option>
            <option value="owner">Only me (the creating wallet)</option>
            <option value="allowlist">Me and listed resolvers</option>
            <option value="anyone_after_grace">Me and resolvers, then anyone after a grace period</option>
          </select>
        </label>

        {needsResolvers ? (
          <div className="space-y-2">
            <p className="text-xs text-black/60">Resolver addresses{policy === "allowlist" ? " (at least one)" : " (optional)"}</p>
            {resolvers.map((address, index) => (
              <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-1" key={index}>
                <Input aria-label={`Resolver ${index + 1}`} disabled={disabled} onChange={(e) => onChange({ resolvers: resolvers.map((r, i) => (i === index ? e.currentTarget.value : r)) })} placeholder="0x..." value={address} />
                <Button aria-label={`Remove resolver ${index + 1}`} disabled={disabled} onClick={() => onChange({ resolvers: resolvers.filter((_, i) => i !== index) })} size="icon" type="button" variant="ghost">
                  <Trash2 className="size-4" aria-hidden />
                </Button>
              </div>
            ))}
            <Button disabled={disabled} onClick={() => onChange({ resolvers: [...resolvers, ""] })} size="sm" type="button" variant="outline" className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
              <Plus className="size-4" aria-hidden />
              Add resolver
            </Button>
          </div>
        ) : null}

        {policy === "anyone_after_grace" ? (
          <label className="grid gap-1 text-xs text-black/60">
            Grace period after the resolution date (hours)
            <Input aria-label="Grace period in hours" disabled={disabled} inputMode="decimal" onChange={(e) => onChange({ graceSeconds: fromUnit(e.currentTarget.value, HOUR) })} placeholder="24" value={toUnit(value.graceSeconds, HOUR)} />
          </label>
        ) : null}

        <label className="grid gap-1 text-xs text-black/60">
          Refund window after the resolution date (days, 0 = off)
          <Input aria-label="Refund window in days" disabled={disabled} inputMode="decimal" onChange={(e) => onChange({ refundAfterSeconds: fromUnit(e.currentTarget.value, DAY) })} placeholder="14" value={toUnit(value.refundAfterSeconds, DAY)} />
        </label>

        <label className="flex items-center gap-2 text-xs text-black/70">
          <input aria-label="Allow owner void" checked={Boolean(value.allowAdminVoid)} disabled={disabled} onChange={(e) => onChange({ allowAdminVoid: e.currentTarget.checked, voidDelaySeconds: e.currentTarget.checked ? value.voidDelaySeconds || DAY : 0 })} type="checkbox" />
          Let me void the market (refund everyone, never a winner) after an announced delay
        </label>
        {value.allowAdminVoid ? (
          <label className="grid gap-1 text-xs text-black/60">
            Announcement delay (hours)
            <Input aria-label="Void delay in hours" disabled={disabled} inputMode="decimal" onChange={(e) => onChange({ voidDelaySeconds: fromUnit(e.currentTarget.value, HOUR) })} placeholder="24" value={toUnit(value.voidDelaySeconds, HOUR)} />
          </label>
        ) : null}
      </div>
    </FieldShell>
  );
}

// ── Lint panel ───────────────────────────────────────────────────────────────

export function LintPanel({ issues }: { issues: LintIssue[] }) {
  const shown = issues.filter((issue) => issue.severity !== "error");
  if (shown.length === 0) return null;
  return (
    <section className="rounded-md border border-black/10 bg-white/60 px-4 py-3 text-xs">
      <p className="font-medium text-black">Draft check</p>
      <ul className="mt-2 space-y-1.5">
        {shown.map((issue) => (
          <li className={cn("flex gap-2", issue.severity === "warning" ? "text-amber-800" : "text-black/60")} key={`${issue.code}:${issue.path}`}>
            {issue.severity === "warning" ? <TriangleAlert className="mt-0.5 size-3.5 shrink-0" aria-hidden /> : <Info className="mt-0.5 size-3.5 shrink-0" aria-hidden />}
            <span>{issue.message}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}

// ── SourceCheck (advisory) ───────────────────────────────────────────────────

type Verdict = { found: boolean; status: string; why: string; checkedAt: string } | null;

const VERDICT_LABELS: Record<string, string> = {
  usable: "can settle this market",
  readable_irrelevant: "readable, but does not settle this market",
  paywall: "paywalled",
  login: "needs a login",
  consent: "consent wall",
  bot_check: "bot check",
  empty: "rendered empty",
  error: "could not be read",
};

export function SourceCheckPanel({
  claim,
  disabled,
  onRead,
  onRun,
  sources,
}: {
  claim: string;
  disabled: boolean;
  onRead: (url: string, claim: string) => Promise<Verdict>;
  onRun: (url: string, claim: string) => Promise<Verdict>;
  sources: string[];
}) {
  const [verdicts, setVerdicts] = useState<Record<string, Verdict | "loading" | string>>({});
  const urls = sources.map((s) => (/^https?:\/\//i.test(s) ? s : `https://${s}/`));
  if (urls.length === 0 || !claim) return null;

  async function act(url: string, run: boolean) {
    setVerdicts((current) => ({ ...current, [url]: "loading" }));
    try {
      const verdict = await (run ? onRun(url, claim) : onRead(url, claim));
      setVerdicts((current) => ({ ...current, [url]: verdict }));
    } catch (error) {
      setVerdicts((current) => ({ ...current, [url]: error instanceof Error ? error.message : "Check failed." }));
    }
  }

  return (
    <section className="rounded-md border border-black/10 bg-white/60 px-4 py-3 text-xs">
      <p className="flex items-center gap-1.5 font-medium text-black">
        <SearchCheck className="size-3.5" aria-hidden />
        Source check (advisory)
      </p>
      <p className="mt-1 text-black/50">
        Asks GenLayer validators whether each page can settle this market. Advisory only: it never blocks creation. A bare domain is checked at its homepage; a deep URL is checked as given. A new check is a transaction and takes minutes.
      </p>
      <ul className="mt-2 space-y-2">
        {urls.map((url) => {
          const state = verdicts[url];
          return (
            <li className="flex flex-col gap-1 rounded bg-black/5 px-2 py-1.5" key={url}>
              <span className="break-all font-mono text-[0.7rem] text-black/70">{url}</span>
              <div className="flex flex-wrap items-center gap-2">
                {state === "loading" ? <Spinner className="size-3" /> : null}
                {state && typeof state === "object" ? (
                  <span className={state.found && state.status === "usable" ? "text-[color:var(--brand-lavender)]" : "text-amber-800"}>
                    {state.found ? `${VERDICT_LABELS[state.status] ?? state.status}${state.why ? `: ${state.why}` : ""}` : "Not checked yet."}
                  </span>
                ) : null}
                {typeof state === "string" && state !== "loading" ? <span className="text-destructive">{state}</span> : null}
                <button className="underline decoration-black/30 underline-offset-2 hover:text-black" disabled={disabled || state === "loading"} onClick={() => void act(url, false)} type="button">
                  Cached verdict
                </button>
                <button className="underline decoration-black/30 underline-offset-2 hover:text-black" disabled={disabled || state === "loading"} onClick={() => void act(url, true)} type="button">
                  Run check
                </button>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

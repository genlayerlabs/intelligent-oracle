"use client";

import { AlertCircle, AtSign, Ban, Check, Clock, Globe2, Hourglass, Link2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import type { AttemptView, ResolutionSource, ResolutionSummary } from "@/lib/resolution-timeline";

interface ResolutionSummaryPanelProps {
  summary: ResolutionSummary;
}

export function formatTimestamp(iso?: string): string {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "";
  const diffMs = Date.now() - date.getTime();
  if (diffMs < 0) return date.toLocaleString();
  const minutes = Math.floor(diffMs / 60_000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours} hr ago`;
  const days = Math.floor(hours / 24);
  if (days < 30) return `${days} day${days === 1 ? "" : "s"} ago`;
  return date.toLocaleDateString();
}

export function formatDateTime(iso?: string): string {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit", timeZoneName: "short" });
}

function SourceChip({ source }: { source: ResolutionSource }) {
  const Icon = source.kind === "domain" ? Globe2 : source.kind === "post" ? AtSign : Link2;
  return (
    <Badge variant="outline" className="gap-1.5 font-normal">
      <Icon className="size-3" aria-hidden />
      <span className="max-w-[20rem] truncate">{source.value}</span>
    </Badge>
  );
}

function SourcesRow({ sources }: { sources: ResolutionSource[] }) {
  if (sources.length === 0) return null;
  return (
    <div className="mt-4 flex flex-wrap gap-2">
      {sources.map((source) => (
        <SourceChip key={`${source.kind}:${source.value}`} source={source} />
      ))}
    </div>
  );
}

function ConsensusReasoning({ text }: { text?: string }) {
  if (!text?.trim()) return null;
  return <p className="mt-5 max-w-3xl whitespace-pre-wrap text-sm leading-relaxed text-black/75">{text}</p>;
}

function attemptTone(status: string) {
  if (status === "resolved") return "border-[color:var(--brand-lavender)]/30 text-[color:var(--brand-lavender)]";
  if (status === "error") return "border-destructive/30 text-destructive";
  return "border-black/15 text-black/60";
}

function AttemptCard({ attempt }: { attempt: AttemptView }) {
  const when = formatTimestamp(attempt.recordedAt);
  return (
    <article className="rounded-md border border-black/10 bg-white/55 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="font-mono text-xs uppercase tracking-wide text-muted-foreground">
          Attempt {attempt.index + 1}
          {when ? <span className="normal-case tracking-normal"> · {when}</span> : null}
        </p>
        <div className="flex flex-wrap gap-1.5">
          <Badge variant="outline" className={`font-normal ${attemptTone(attempt.status)}`}>
            {attempt.status}
          </Badge>
          {attempt.outcome ? (
            <Badge variant="outline" className="font-normal text-foreground">
              {attempt.outcome}
            </Badge>
          ) : null}
          {attempt.held ? (
            <Badge variant="outline" className="border-amber-500/30 font-normal text-amber-700">
              held until deadline
            </Badge>
          ) : null}
        </div>
      </div>
      {attempt.reasoning ? (
        <p className="mt-3 max-h-48 overflow-auto whitespace-pre-wrap text-sm leading-relaxed text-black">{attempt.reasoning}</p>
      ) : null}
      {attempt.evidence ? (
        <p className="mt-2 max-h-24 overflow-auto whitespace-pre-wrap text-xs text-black/55">Evidence: {attempt.evidence}</p>
      ) : null}
      <dl className="mt-3 grid gap-1 text-xs text-black/55">
        {attempt.evidenceUrl ? (
          <div className="flex gap-1.5">
            <dt className="shrink-0">Evidence URL:</dt>
            <dd className="min-w-0 break-all">
              <a href={attempt.evidenceUrl} target="_blank" rel="noreferrer" className="text-[color:var(--brand-blue)] hover:underline">{attempt.evidenceUrl}</a>
            </dd>
          </div>
        ) : null}
        {attempt.sources.length > 0 ? (
          <div className="flex gap-1.5">
            <dt className="shrink-0">Verdict rests on:</dt>
            <dd className="min-w-0 break-all">{attempt.sources.join(", ")}</dd>
          </div>
        ) : null}
        <div className="flex gap-1.5">
          <dt className="shrink-0">Key:</dt>
          <dd className="min-w-0 break-all font-mono">{attempt.attemptKey}</dd>
        </div>
        {attempt.caller ? (
          <div className="flex gap-1.5">
            <dt className="shrink-0">Caller:</dt>
            <dd className="min-w-0 break-all font-mono">{attempt.caller}</dd>
          </div>
        ) : null}
      </dl>
    </article>
  );
}

/** The on-chain attempt log (newest first). */
export function AttemptLog({ attempts }: { attempts: AttemptView[] }) {
  if (attempts.length === 0) {
    return (
      <p className="rounded-md border border-dashed border-black/15 bg-white/45 p-5 text-sm text-black/55">
        No resolution attempts yet. Attempts that revert (for example a source that was temporarily unreachable) are not recorded.
      </p>
    );
  }
  return (
    <div className="space-y-3">
      {attempts.map((attempt) => (
        <AttemptCard key={`${attempt.index}-${attempt.attemptKey}`} attempt={attempt} />
      ))}
    </div>
  );
}

function TimingNote({ summary }: { summary: ResolutionSummary }) {
  if (summary.resolutionMode === "event_before_deadline") {
    return (
      <p className="mt-3 text-xs text-muted-foreground">
        Deadline: {formatDateTime(summary.resolutionDate)}. The event can resolve the market before it
        {summary.deadlinePassed ? "; the deadline has passed." : "."}
      </p>
    );
  }
  if (summary.opensAt) {
    return (
      <p className="mt-3 text-xs text-muted-foreground">
        {summary.locked ? "Resolution opens" : "Resolution opened"}: {formatDateTime(summary.opensAt)}
      </p>
    );
  }
  return null;
}

function PendingVoidBanner({ summary }: { summary: ResolutionSummary }) {
  if (!summary.pendingVoid) return null;
  return (
    <div className="mt-5 flex items-start gap-3 rounded-md border border-amber-500/30 bg-warning-soft p-4 text-sm text-amber-800">
      <Hourglass className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div>
        <p className="font-medium">The owner announced a void</p>
        <p className="mt-1">
          {summary.pendingVoid.reason ? `Reason: ${summary.pendingVoid.reason}. ` : ""}
          {summary.pendingVoid.executable
            ? "The delay has passed: the owner can now void the market (no winner, refund)."
            : `It can execute after ${formatDateTime(summary.pendingVoid.executableAt)}.`}{" "}
          A resolution that lands first wins.
        </p>
      </div>
    </div>
  );
}

function RefundNote({ summary }: { summary: ResolutionSummary }) {
  if (!summary.refund || summary.status === "resolved" || summary.status === "void") return null;
  return (
    <p className="mt-2 text-xs text-muted-foreground">
      Refund window: {summary.refund.expirable
        ? "open. Anyone can expire this market (void, refund)."
        : `if still unresolved, anyone can expire it from ${formatDateTime(summary.refund.expiresAt)}.`}
    </p>
  );
}

export function ResolutionSummaryPanel({ summary }: ResolutionSummaryPanelProps) {
  if (summary.status === "resolved") {
    const timestampLabel = formatTimestamp(summary.resolvedAt);
    return (
      <section aria-labelledby="resolution-summary-heading" className="brand-surface rounded-md p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0 space-y-1">
            <h2 id="resolution-summary-heading" className="text-2xl font-light tracking-normal text-black sm:text-3xl">
              Outcome: {summary.outcome}
            </h2>
            {summary.title ? <p className="break-words text-base text-black/60">{summary.title}</p> : null}
          </div>
          <Badge variant="outline" className="shrink-0 gap-1.5 border-accent-foreground/30 bg-accent text-accent-foreground">
            <Check className="size-3" aria-hidden />
            Final
            {timestampLabel ? <span className="font-normal text-accent-foreground/80"> · {timestampLabel}</span> : null}
          </Badge>
        </div>
        <SourcesRow sources={summary.sources} />
        <ConsensusReasoning text={summary.consensusReasoning} />
        <p className="mt-4 text-xs text-muted-foreground">
          Validators each read the sources and ran the model on their own; the outcome was recorded only when their normalized answers agreed.
        </p>
      </section>
    );
  }

  if (summary.status === "void") {
    return (
      <section aria-labelledby="resolution-summary-heading" className="brand-surface rounded-md p-6">
        <h2 id="resolution-summary-heading" className="flex items-center gap-2 text-2xl font-light tracking-normal text-black sm:text-3xl">
          <Ban className="size-6 shrink-0" aria-hidden />
          Void: no winner, refund
        </h2>
        {summary.title ? <p className="mt-1 break-words text-base text-black/60">{summary.title}</p> : null}
        <p className="mt-4 text-sm text-black/70">
          {summary.voidKind === "expired"
            ? "The refund window passed without a final outcome, so the market expired."
            : `The owner voided the market after the announced delay${summary.voidReason ? `: ${summary.voidReason}` : "."}`}
        </p>
      </section>
    );
  }

  if (summary.status === "error") {
    const last = summary.lastAttempt;
    return (
      <section aria-labelledby="resolution-summary-heading" className="brand-surface rounded-md border-destructive/30 p-6">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div className="min-w-0 space-y-1">
            <h2 id="resolution-summary-heading" className="flex items-center gap-2 text-2xl font-semibold tracking-tight text-destructive">
              <AlertCircle className="size-6 shrink-0" aria-hidden />
              Last attempt failed
            </h2>
            {summary.title ? <p className="break-words text-base text-black/60">{summary.title}</p> : null}
          </div>
          <Badge variant="outline" className="shrink-0 border-destructive/30 font-normal text-destructive">
            Retryable
          </Badge>
        </div>
        <SourcesRow sources={summary.sources} />
        <ConsensusReasoning text={summary.consensusReasoning} />
        <p className="mt-5 text-sm text-black/60">
          The verdict was ERROR or not one of the listed outcomes{last?.outcome ? ` (${last.outcome})` : ""}. The market is still open: check the wording and resolve again.
        </p>
        <PendingVoidBanner summary={summary} />
        <RefundNote summary={summary} />
      </section>
    );
  }

  const deploying = summary.status === "deploying";
  return (
    <section aria-labelledby="resolution-summary-heading" className="brand-surface rounded-md p-6">
      <div className="space-y-1">
        <h2 id="resolution-summary-heading" className="flex items-center gap-2 text-2xl font-light tracking-normal text-black">
          {deploying ? <Clock className="size-5" aria-hidden /> : null}
          {deploying ? "Deploying" : summary.attempts.length > 0 ? "Undetermined so far" : "Pending resolution"}
        </h2>
        {summary.title ? <p className="text-base text-black/60">{summary.title}</p> : null}
      </div>

      <SourcesRow sources={summary.sources} />

      <p className="mt-5 max-w-2xl text-sm leading-relaxed text-black/75">
        {deploying
          ? "The create transaction is waiting for finality. The oracle contract deploys once it is finalized; this page updates on its own."
          : summary.attempts.length > 0
            ? "Validators could not settle the market from the evidence so far (UNDETERMINED). It stays open: resolve again with better evidence or later."
            : "Validators independently read the sources and run the resolution prompt. The outcome is recorded only when their normalized answers agree."}
      </p>

      <ConsensusReasoning text={summary.attempts.length > 0 ? summary.consensusReasoning : undefined} />
      <PendingVoidBanner summary={summary} />
      {!deploying ? <TimingNote summary={summary} /> : null}
      <RefundNote summary={summary} />
    </section>
  );
}

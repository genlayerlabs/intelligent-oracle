"use client";

import { Ban, Clock, ExternalLink, Hourglass, RefreshCw, Rocket, Undo2 } from "lucide-react";
import type { Address } from "genlayer-js/types";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AddressText } from "@/components/address";
import { AppHeader } from "@/components/app-header";
import { BrandMark } from "@/components/brand/brand-mark";
import { WaveDecoration } from "@/components/brand/wave-decoration";
import { AttemptLog, formatDateTime, ResolutionSummaryPanel } from "@/components/oracle/resolution-summary";
import { StatusBadge } from "@/components/status-badge";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Spinner } from "@/components/ui/spinner";
import { normalizeEvidenceUrlForDomains, normalizePostUrlForHandle, normalizeSourceDomain } from "@/lib/evidence-url";
import {
  newAttemptKey,
  outcomeCodeLabel,
  refundWindow,
  resolvePermission,
  statusInfo,
  timeRule,
  voidState,
  type Oracle,
} from "@/lib/oracle-state";
import { buildResolutionSummary } from "@/lib/resolution-timeline";
import { useGenLayer } from "@/lib/use-genlayer";
import { useOpenWalletConnection } from "@/lib/use-privy-wallet";

interface OracleDetailsPageProps {
  address: string;
}

type DialogKind = "resolve" | "announce_void" | "set_anchor" | null;

const POLICY_LABELS: Record<string, string> = {
  owner: "Owner only",
  allowlist: "Owner and listed resolvers",
  anyone: "Anyone",
  anyone_after_grace: "Owner and resolvers, then anyone after a grace period",
};

function formatSeconds(seconds: number) {
  if (!seconds) return "Off";
  const days = seconds / 86400;
  if (Number.isInteger(days)) return `${days} day${days === 1 ? "" : "s"}`;
  const hours = seconds / 3600;
  if (Number.isInteger(hours)) return `${hours} hour${hours === 1 ? "" : "s"}`;
  return `${seconds} s`;
}

function evidencePlaceholder(oracle?: Oracle) {
  if (oracle?.kind === "tweet_proxy") return `https://x.com/${oracle.target_handle || "handle"}/status/...`;
  const domain = (oracle?.data_source_domains ?? []).map(normalizeSourceDomain).find(Boolean);
  return domain ? `https://${domain}/...` : "https://example.com/result";
}

function sameAddress(a?: string, b?: string) {
  return Boolean(a && b && a.toLowerCase() === b.toLowerCase());
}

export function OracleDetailsPage({ address }: OracleDetailsPageProps) {
  const {
    network,
    readReady,
    readConfigError,
    oracles,
    loading,
    lastError,
    walletAddress,
    walletConnected,
    fetchOracle,
    fetchAttempts,
    resolveOracle,
    callOracle,
  } = useGenLayer();
  const openWalletConnection = useOpenWalletConnection("Connect your wallet to sign this transaction.");
  const [oracle, setOracle] = useState<Oracle | undefined>();
  const [now, setNow] = useState(() => Date.now());
  const [dialog, setDialog] = useState<DialogKind>(null);
  const [dialogInput, setDialogInput] = useState("");
  const [actionError, setActionError] = useState("");
  const [actionNotice, setActionNotice] = useState("");
  const [detailsError, setDetailsError] = useState("");
  const [busy, setBusy] = useState<string | null>(null);
  // One attempt key per resolve click, reused when the same evidence is retried after a
  // [TRANSIENT] revert or a timeout (resending the same key and URL is a no-op on-chain).
  const [pendingAttempt, setPendingAttempt] = useState<{ key: string; url: string } | null>(null);

  const summary = useMemo(() => (oracle ? buildResolutionSummary(oracle, now) : null), [oracle, now]);
  const status = oracle ? statusInfo(oracle) : undefined;
  const rule = oracle ? timeRule(oracle, now) : { locked: false };
  const permission = oracle ? resolvePermission(oracle, walletAddress, now) : { allowed: false };
  const pendingVoid = oracle ? voidState(oracle, now) : { pending: false, executable: false };
  const refund = oracle ? refundWindow(oracle, now) : { enabled: false, expirable: false };
  const isOwner = sameAddress(walletAddress, oracle?.owner);
  const isTweet = oracle?.kind === "tweet_proxy";
  const anchorMissing = Boolean(isTweet && oracle?.anchor_required && !oracle?.anchor_url);

  // A network switch starts over: nothing read on the previous network (the oracle, or a
  // "contract not found" error) carries over to the new one.
  const activeNetwork = useRef(network.id);
  useEffect(() => {
    if (activeNetwork.current === network.id) return;
    activeNetwork.current = network.id;
    setOracle(undefined);
    setDetailsError("");
    setActionError("");
    setActionNotice("");
  }, [network.id]);

  useEffect(() => {
    const cached = oracles.find((item) => item.address.toLowerCase() === address.toLowerCase());
    if (cached) setOracle((current) => current ?? cached);
  }, [address, oracles]);

  // Reading a known address needs only a read endpoint, not a factory.
  const refreshOracle = useCallback(async () => {
    if (!readReady) return;
    const oracleAddress = address as Address;
    const networkId = network.id;
    try {
      const fresh = await fetchOracle(oracleAddress);
      // get_dict carries the attempts too; read them through get_attempt when it did not.
      if (fresh.attempt_count > fresh.attempts.length) {
        fresh.attempts = await fetchAttempts(oracleAddress);
      }
      if (activeNetwork.current !== networkId) return;
      setOracle(fresh);
      setDetailsError("");
    } catch (error) {
      if (activeNetwork.current !== networkId) return;
      const message = error instanceof Error ? error.message : "Unable to refresh oracle details.";
      setDetailsError(oracle?.deploying ? "" : message);
    }
    setNow(Date.now());
  }, [address, fetchAttempts, fetchOracle, network.id, oracle?.deploying, readReady]);

  useEffect(() => {
    if (!readReady) return;
    // Stop polling once the oracle is final (Resolved or Void). Error is retryable in v2.
    if (status?.final) return;
    let cancelled = false;
    const refresh = async () => {
      if (!cancelled) await refreshOracle();
    };
    void refresh().catch(() => undefined);
    const interval = window.setInterval(refresh, 15000);
    return () => {
      cancelled = true;
      window.clearInterval(interval);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status?.final, readReady, address, network.id]);

  function requireWallet() {
    if (walletConnected) return true;
    openWalletConnection();
    setActionError("Connect your wallet to continue.");
    return false;
  }

  async function run(label: string, action: () => Promise<unknown>, notice: string) {
    setBusy(label);
    setActionError("");
    setActionNotice("");
    try {
      await action();
      setActionNotice(notice);
      setDialog(null);
      setDialogInput("");
      await refreshOracle();
      return true;
    } catch (error) {
      setActionError(error instanceof Error ? error.message : `${label} failed.`);
      return false;
    } finally {
      setBusy(null);
    }
  }

  function openResolution() {
    if (!oracle) return;
    if (rule.locked) {
      setActionError(`Resolution opens ${formatDateTime(summary?.opensAt)}.`);
      return;
    }
    if (!requireWallet()) return;
    if (!permission.allowed) {
      setActionError(permission.reason ?? "This wallet may not resolve this oracle.");
      return;
    }
    if (!isTweet && oracle.resolution_urls.length > 0) {
      void submitResolution("");
      return;
    }
    setDialogInput("");
    setActionError("");
    setDialog("resolve");
  }

  async function submitResolution(evidence: string) {
    if (!oracle) return;
    let evidenceForTx = evidence.trim();
    const sentinel = oracle.no_event_sentinel;
    if (isTweet) {
      if (!(sentinel && evidenceForTx === sentinel)) {
        const checked = normalizePostUrlForHandle(evidenceForTx, oracle.target_handle ?? "");
        if (!checked.success) {
          setActionError(checked.error);
          return;
        }
        evidenceForTx = checked.url;
      }
    } else if (oracle.resolution_urls.length === 0) {
      const checked = normalizeEvidenceUrlForDomains(evidenceForTx, oracle.data_source_domains);
      if (!checked.success) {
        setActionError(checked.error);
        return;
      }
      evidenceForTx = checked.url;
      setDialogInput(evidenceForTx);
    }
    const key = pendingAttempt && pendingAttempt.url === evidenceForTx ? pendingAttempt.key : newAttemptKey();
    setPendingAttempt({ key, url: evidenceForTx });
    const ok = await run("Resolve", () => resolveOracle(address as Address, evidenceForTx, key), "Attempt recorded. See the attempt log below.");
    if (ok) setPendingAttempt(null);
  }

  const resolveDisabled = !oracle || Boolean(busy) || rule.locked || Boolean(status?.final) || status?.kind === "deploying";
  const resolveTitle = rule.locked
    ? `Resolution opens ${formatDateTime(summary?.opensAt)}`
    : !permission.allowed && walletConnected
      ? permission.reason
      : anchorMissing
        ? "The owner must set the anchor post first."
        : undefined;

  return (
    <div className="brand-app-shell relative isolate min-h-screen overflow-hidden text-[#2e2e2e]">
      <AppHeader active="explorer" />

      <WaveDecoration
        aria-hidden
        className="pointer-events-none fixed inset-x-0 top-20 -z-10 h-80 w-full opacity-45 [mask-image:linear-gradient(to_bottom,black,transparent)]"
      />

      <main className="relative z-10 mx-auto w-[90%] min-w-0 max-w-[1300px] pb-12 pt-28">
        <header className="brand-surface relative isolate overflow-hidden rounded-md p-6 md:p-8">
          <div aria-hidden className="pointer-events-none absolute inset-x-0 top-0 -z-10 h-1 bg-[image:var(--gradient-brand)]" />
          <div className="flex flex-col gap-6 lg:flex-row lg:items-start lg:justify-between">
            <div className="min-w-0">
              <div className="mb-4 flex flex-wrap items-center gap-3">
                <span className="brand-icon-frame">
                  <BrandMark className="size-4" />
                </span>
                <span className="text-xs font-medium uppercase tracking-[0.18em] text-black/45">
                  Oracle · {network.label}
                  {oracle?.kind ? ` · ${oracle.kind}` : ""}
                </span>
                {oracle ? <StatusBadge status={oracle.status} deploying={oracle.deploying} /> : null}
              </div>
              <h1 className="break-words text-[clamp(2rem,5vw,4.5rem)] font-light leading-none tracking-normal text-black">
                {oracle?.title || "Oracle details"}
              </h1>
              <p className="mt-4 break-all font-mono text-xs text-black/55 sm:text-sm">
                <AddressText address={address} showFull />
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button type="button" variant="outline" onClick={() => void refreshOracle()} disabled={!readReady || loading} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
                {loading ? <Spinner /> : <RefreshCw className="size-4" aria-hidden />}
                Refresh
              </Button>
              {refund.expirable ? (
                <Button type="button" variant="outline" disabled={Boolean(busy)} onClick={() => requireWallet() && void run("Expire", () => callOracle(address as Address, "expire"), "The market expired: void, refund.")} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
                  {busy === "Expire" ? <Spinner /> : <Undo2 className="size-4" aria-hidden />}
                  Expire (refund)
                </Button>
              ) : null}
              <Button type="button" onClick={openResolution} disabled={resolveDisabled} title={resolveTitle} className="bg-black text-white hover:bg-[color:var(--brand-lavender)]">
                {rule.locked ? <Clock className="size-4" aria-hidden /> : busy === "Resolve" ? <Spinner /> : <Rocket className="size-4" aria-hidden />}
                {rule.locked
                  ? `Opens ${summary?.opensAt ? new Date(summary.opensAt).toLocaleDateString() : ""}`
                  : busy === "Resolve"
                    ? "Resolving"
                    : status?.kind === "error"
                      ? "Retry resolution"
                      : "Resolve"}
              </Button>
            </div>
          </div>
          {oracle && !status?.final && !permission.allowed && permission.reason && walletConnected ? (
            <p className="mt-4 text-sm text-black/55">{permission.reason}</p>
          ) : null}
          {oracle && !status?.final && !walletConnected && oracle.resolve_policy !== "anyone" ? (
            <p className="mt-4 text-sm text-black/55">Resolve policy: {POLICY_LABELS[oracle.resolve_policy ?? "owner"]}. Connect an allowed wallet to resolve.</p>
          ) : null}
        </header>

        {[readConfigError, lastError, detailsError, actionError].filter((value, index, all) => value && all.indexOf(value) === index).map((message) => (
          <div key={message} className="mt-6 rounded-md border border-destructive/20 bg-destructive/10 p-4 text-sm text-destructive">
            {message}
          </div>
        ))}
        {actionNotice ? (
          <div className="mt-6 rounded-md border border-[color:var(--brand-lavender)]/30 bg-[color:color-mix(in_oklab,var(--brand-lavender)_10%,white)] p-4 text-sm text-black/70">
            {actionNotice}
          </div>
        ) : null}

        {!oracle ? (
          <div className="brand-surface mt-6 flex min-h-72 items-center justify-center gap-2 rounded-md text-sm text-black/55">
            {readReady || !readConfigError ? (
              <>
                <Spinner />
                Loading oracle details
              </>
            ) : (
              <div className="max-w-md text-center">
                <p className="font-medium text-black">Network configuration required</p>
                <p className="mt-1">{readConfigError}</p>
              </div>
            )}
          </div>
        ) : (
          <>
            {summary ? (
              <div className="mt-6">
                <ResolutionSummaryPanel summary={summary} />
              </div>
            ) : null}

            {isOwner && !status?.final ? (
              <OwnerPanel
                busy={busy}
                oracle={oracle}
                pendingVoid={pendingVoid}
                anchorMissing={anchorMissing}
                onAnnounce={() => { setDialogInput(""); setDialog("announce_void"); }}
                onCancel={() => void run("Cancel void", () => callOracle(address as Address, "cancel_void"), "Void announcement withdrawn.")}
                onExecute={() => void run("Execute void", () => callOracle(address as Address, "execute_void"), "The market is void: no winner, refund.")}
                onSetAnchor={() => { setDialogInput(""); setDialog("set_anchor"); }}
              />
            ) : null}

            <div className="mt-6 grid gap-6 xl:grid-cols-[minmax(0,1fr)_460px]">
              <section className="brand-surface overflow-hidden rounded-md">
                <div className="border-b border-black/10 bg-white/55 p-5">
                  <p className="text-xs font-medium uppercase tracking-[0.18em] text-black/45">Market</p>
                  <h2 className="mt-1 text-2xl font-light text-black">Definition</h2>
                  <p className="mt-3 text-sm leading-6 text-black/60">{oracle.description || "No description"}</p>
                </div>
                <dl className="divide-y divide-black/10">
                  <DetailRow label="Outcome" value={oracle.outcome || "Not yet determined"} />
                  <DetailRow label="Outcome code" value={outcomeCodeLabel(oracle)} />
                  <DetailList label="Potential outcomes" values={oracle.potential_outcomes} />
                  <DetailList label="Rules" values={oracle.rules} />
                  {isTweet ? (
                    <>
                      <DetailRow label="Account" value={oracle.target_handle ? `@${oracle.target_handle}` : undefined} />
                      <DetailRow label="Evidence proxy" value={oracle.evidence_proxy_url} />
                      <DetailRow label="Anchor post" value={oracle.anchor_url || (oracle.anchor_required ? "Not set yet (required before resolving)" : "Not required")} />
                      {oracle.no_event_sentinel ? <DetailRow label="No-event sentinel" value={oracle.no_event_sentinel} /> : null}
                    </>
                  ) : (
                    <>
                      <DetailList label="Source domains" values={oracle.data_source_domains} emptyText="This oracle uses fixed resolution URLs." />
                      <DetailList label="Resolution URLs" values={oracle.resolution_urls} emptyText="Evidence URLs are supplied per attempt." linkValues />
                    </>
                  )}
                  <DetailRow
                    label={oracle.resolution_mode === "event_before_deadline" ? "Deadline" : "Resolution opens"}
                    value={formatDateTime(oracle.resolution_date)}
                  />
                  <DetailRow label="Resolution mode" value={oracle.resolution_mode === "event_before_deadline" ? "Event before deadline" : "Not before date"} />
                  {oracle.no_event_outcome ? <DetailRow label="No-event outcome" value={oracle.no_event_outcome} /> : null}
                  <DetailRow label="Who can resolve" value={POLICY_LABELS[oracle.resolve_policy ?? "owner"] ?? oracle.resolve_policy} />
                  {oracle.resolvers.length > 0 ? <DetailList label="Resolvers" values={oracle.resolvers} /> : null}
                  {oracle.resolve_policy === "anyone_after_grace" ? <DetailRow label="Grace period" value={formatSeconds(oracle.grace_seconds)} /> : null}
                  <DetailRow label="Owner void" value={oracle.allow_admin_void ? `Allowed, announced ${formatSeconds(oracle.void_delay_seconds)} ahead` : "Not allowed"} />
                  <DetailRow label="Refund window" value={oracle.refund_after_seconds ? `${formatSeconds(oracle.refund_after_seconds)} after the resolution date` : "Off"} />
                  <DetailRow label="Owner" value={oracle.owner} mono />
                  <DetailRow label="Market id" value={oracle.prediction_market_id} mono />
                  <DetailRow label="Contract version" value={oracle.contract_version ?? "1.x"} />
                  {oracle.admin_log.length > 0 ? (
                    <DetailList label="Admin log" values={oracle.admin_log.map((entry) => `${entry.at} · ${entry.action}${entry.reason ? `: ${entry.reason}` : ""}`)} />
                  ) : null}
                </dl>
              </section>

              <section className="brand-surface overflow-hidden rounded-md">
                <div className="border-b border-black/10 bg-white/55 p-5">
                  <p className="text-xs font-medium uppercase tracking-[0.18em] text-black/45">On-chain</p>
                  <h2 className="mt-1 text-2xl font-light text-black">Attempt log</h2>
                  <p className="mt-1 text-sm text-black/55">
                    {oracle.attempt_count} {oracle.attempt_count === 1 ? "attempt" : "attempts"} recorded by the contract
                  </p>
                </div>
                <div className="max-h-[calc(100vh-16rem)] overflow-y-auto p-3">
                  <AttemptLog attempts={summary?.attempts ?? []} />
                </div>
              </section>
            </div>
          </>
        )}
      </main>

      <Dialog open={dialog !== null} onOpenChange={(open) => { if (!open) setDialog(null); }}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {dialog === "resolve" ? (isTweet ? "Post to resolve from" : "Evidence URL") : dialog === "announce_void" ? "Announce a void" : "Set the anchor post"}
            </DialogTitle>
            <DialogDescription>
              {dialog === "resolve"
                ? isTweet
                  ? `A permalink to a post by @${oracle?.target_handle ?? ""}.${oracle?.no_event_sentinel && rule.deadlinePassed ? ` After the deadline you can also submit "${oracle.no_event_sentinel}" for no qualifying post.` : ""}`
                  : `One page on ${oracle?.data_source_domains.join(", ") || "an allowed domain"} (subdomains count) that shows the result.`
                : dialog === "announce_void"
                  ? `Participants see the announcement. You can execute the void after ${formatSeconds(oracle?.void_delay_seconds ?? 0)}; a resolution that lands first wins.`
                  : "Posts at or before the anchor cannot resolve the market. You can set it once."}
            </DialogDescription>
          </DialogHeader>
          <Input
            value={dialogInput}
            onChange={(event) => setDialogInput(event.currentTarget.value)}
            placeholder={dialog === "announce_void" ? "Reason (1–500 characters)" : dialog === "set_anchor" ? `https://x.com/${oracle?.target_handle ?? "handle"}/status/...` : evidencePlaceholder(oracle)}
          />
          {dialog === "resolve" && isTweet && oracle?.no_event_sentinel && rule.deadlinePassed ? (
            <Button type="button" variant="outline" onClick={() => setDialogInput(oracle.no_event_sentinel ?? "")} className="border-black/15 bg-transparent text-black">
              No qualifying post by the deadline
            </Button>
          ) : null}
          {actionError ? (
            <div className="rounded-md border border-destructive/20 bg-destructive/10 p-3 text-sm text-destructive">{actionError}</div>
          ) : null}
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setDialog(null)} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
              Cancel
            </Button>
            <Button
              type="button"
              disabled={Boolean(busy) || !dialogInput.trim()}
              onClick={() => {
                if (dialog === "resolve") void submitResolution(dialogInput);
                else if (dialog === "announce_void") void run("Announce void", () => callOracle(address as Address, "announce_void", [dialogInput.trim()]), "Void announced.");
                else void run("Set anchor", () => callOracle(address as Address, "set_anchor", [dialogInput.trim()]), "Anchor post set.");
              }}
              className="bg-black text-white hover:bg-[color:var(--brand-lavender)]"
            >
              {busy ? <Spinner /> : <ExternalLink className="size-4" aria-hidden />}
              {dialog === "resolve" ? "Submit attempt" : dialog === "announce_void" ? "Announce" : "Set anchor"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}

function OwnerPanel({
  busy,
  oracle,
  pendingVoid,
  anchorMissing,
  onAnnounce,
  onCancel,
  onExecute,
  onSetAnchor,
}: {
  busy: string | null;
  oracle: Oracle;
  pendingVoid: ReturnType<typeof voidState>;
  anchorMissing: boolean;
  onAnnounce: () => void;
  onCancel: () => void;
  onExecute: () => void;
  onSetAnchor: () => void;
}) {
  if (!oracle.allow_admin_void && !anchorMissing) return null;
  return (
    <section className="brand-surface mt-6 flex flex-col gap-3 rounded-md p-5 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <p className="text-xs font-medium uppercase tracking-[0.18em] text-black/45">Owner actions</p>
        <p className="mt-1 text-sm text-black/60">
          {anchorMissing
            ? "Set the anchor post before the market can resolve."
            : "Voiding refunds everyone and never picks a winner. It is announced first and executes after the delay."}
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        {anchorMissing ? (
          <Button type="button" variant="outline" disabled={Boolean(busy)} onClick={onSetAnchor} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
            Set anchor post
          </Button>
        ) : null}
        {oracle.allow_admin_void && !pendingVoid.pending ? (
          <Button type="button" variant="outline" disabled={Boolean(busy)} onClick={onAnnounce} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
            <Hourglass className="size-4" aria-hidden />
            Announce void
          </Button>
        ) : null}
        {pendingVoid.pending ? (
          <>
            <Button type="button" variant="outline" disabled={Boolean(busy)} onClick={onCancel} className="border-black/15 bg-transparent text-black hover:bg-black hover:text-white">
              {busy === "Cancel void" ? <Spinner /> : null}
              Cancel void
            </Button>
            <Button type="button" disabled={Boolean(busy) || !pendingVoid.executable} onClick={onExecute} className="bg-black text-white hover:bg-[color:var(--brand-lavender)]">
              {busy === "Execute void" ? <Spinner /> : <Ban className="size-4" aria-hidden />}
              Execute void
            </Button>
          </>
        ) : null}
      </div>
    </section>
  );
}

function DetailRow({ label, value, multiline = false, mono = false }: { label: string; value?: string; multiline?: boolean; mono?: boolean }) {
  return (
    <div className="grid gap-2 px-5 py-4 sm:grid-cols-3 sm:gap-4">
      <dt className="text-sm font-medium text-black/50">{label}</dt>
      <dd className={`text-sm text-black sm:col-span-2 ${multiline ? "whitespace-pre-wrap break-words" : "break-words"} ${mono ? "break-all font-mono text-xs" : ""}`}>
        {value || "Not specified"}
      </dd>
    </div>
  );
}

function DetailList({ label, values, emptyText = "None", linkValues = false }: { label: string; values?: string[]; emptyText?: string; linkValues?: boolean }) {
  return (
    <div className="grid gap-2 px-5 py-4 sm:grid-cols-3 sm:gap-4">
      <dt className="text-sm font-medium text-black/50">{label}</dt>
      <dd className="text-sm text-black sm:col-span-2">
        {values && values.length > 0 ? (
          <ul className="space-y-2">
            {values.map((value, index) => (
              <li key={`${index}-${value}`} className="break-words rounded-md bg-black/5 px-3 py-2">
                {linkValues ? (
                  <a href={value} target="_blank" rel="noreferrer" className="text-[color:var(--brand-blue)] hover:underline">{value}</a>
                ) : value}
              </li>
            ))}
          </ul>
        ) : (
          <span className="text-black/55">{emptyText}</span>
        )}
      </dd>
    </div>
  );
}

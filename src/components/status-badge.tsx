import { statusInfo } from "@/lib/oracle-state";

interface StatusBadgeProps {
  status?: string;
  deploying?: boolean;
}

/** Oracle status pill. v2 statuses: Active, Error (retryable), Resolved, Void. */
export function StatusBadge({ status, deploying }: StatusBadgeProps) {
  const known = deploying || ["Active", "Error", "Resolved", "Void"].includes(status ?? "");
  const info = known ? statusInfo({ status, deploying }) : undefined;
  const label = info?.label ?? (status || "Unknown");
  const lower = (info?.kind ?? label).toLowerCase();
  const className = lower.includes("resolved")
    ? "border-[color:var(--brand-lavender)]/30 bg-[color:color-mix(in_oklab,var(--brand-lavender)_12%,transparent)] text-[color:var(--brand-lavender)]"
    : lower.includes("error") || lower.includes("fail")
      ? "border-destructive/20 bg-destructive/10 text-destructive"
      : lower.includes("void")
        ? "border-black/20 bg-black/5 text-black/70"
        : lower.includes("pending") || lower.includes("deploying")
          ? "border-amber-500/30 bg-warning-soft text-amber-700"
          : "border-[color:var(--brand-blue)]/20 bg-[color:color-mix(in_oklab,var(--brand-blue)_8%,transparent)] text-[color:var(--brand-blue)]";

  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium ${className}`}>
      {label}
    </span>
  );
}

// ISO date parsing with the contract's rules: a bare date is 00:00 UTC, a datetime without a
// zone is UTC.

const ISO_WHEN = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?)?$/;

export interface ParsedWhen {
  date: Date;
  dateOnly: boolean;
  hasZone: boolean;
}

export function parseIsoWhen(value: string): ParsedWhen | null {
  const trimmed = value.trim();
  const match = ISO_WHEN.exec(trimmed);
  if (!match) return null;
  const [, y, m, d, hh, mm, ss, zone] = match;
  const dayCheck = new Date(Date.UTC(Number(y), Number(m) - 1, Number(d)));
  if (dayCheck.getUTCFullYear() !== Number(y) || dayCheck.getUTCMonth() !== Number(m) - 1 || dayCheck.getUTCDate() !== Number(d)) {
    return null;
  }
  if (hh === undefined) return { date: dayCheck, dateOnly: true, hasZone: false };
  if (Number(hh) > 23 || Number(mm) > 59 || Number(ss ?? 0) > 59) return null;
  const base = `${y}-${m}-${d}T${hh}:${mm}:${ss ?? "00"}`;
  const zoneText = zone ? (zone === "Z" ? "Z" : zone.length === 5 ? `${zone.slice(0, 3)}:${zone.slice(3)}` : zone) : "Z";
  const date = new Date(`${base}${zoneText}`);
  if (Number.isNaN(date.getTime())) return null;
  return { date, dateOnly: false, hasZone: Boolean(zone) };
}

export function toDate(value: Date | string | undefined): Date {
  if (value instanceof Date) return value;
  if (typeof value === "string") {
    const parsed = parseIsoWhen(value);
    if (parsed) return parsed.date;
    const fallback = new Date(value);
    if (!Number.isNaN(fallback.getTime())) return fallback;
  }
  return new Date();
}

export function utcDay(date: Date): string {
  return date.toISOString().slice(0, 10);
}

const DATE_IN_TEXT = /\b\d{4}-\d{2}-\d{2}\b/g;
// Sentences about publication, deadlines or resolution do not name the event date.
const NON_EVENT_SEGMENT = /\b(archive|archived|deadline|earliest|published|posting|resolution|revised|revision|settle|settled|settlement|subsequent|refund|expire|expires)\b/i;

/** The latest ISO date the market text names as the event date, if any. */
export function latestEventDate(texts: string[]): string | undefined {
  let latest: string | undefined;
  for (const text of texts) {
    for (const segment of text.split(/(?<=[.!?])\s+/)) {
      if (NON_EVENT_SEGMENT.test(segment)) continue;
      for (const match of segment.matchAll(DATE_IN_TEXT)) {
        if (!parseIsoWhen(match[0])) continue;
        if (!latest || match[0] > latest) latest = match[0];
      }
    }
  }
  return latest;
}

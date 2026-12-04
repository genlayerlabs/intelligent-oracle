const URL_SCHEME = /^[a-z][a-z\d+\-.]*:\/\//i;

export type EvidenceUrlResult =
  | { success: true; url: string; hostname: string }
  | { success: false; error: string };

export function normalizeSourceDomain(value: string): string {
  const trimmed = value.trim();
  if (!trimmed) return "";

  const candidate = URL_SCHEME.test(trimmed) ? trimmed : `https://${trimmed}`;
  try {
    return new URL(candidate).hostname.toLowerCase().replace(/^www\./, "");
  } catch {
    return trimmed
      .toLowerCase()
      .replace(/^https?:\/\//, "")
      .replace(/^www\./, "")
      .split("/")[0]
      .trim();
  }
}

export function normalizeEvidenceUrl(value: string): EvidenceUrlResult {
  const trimmed = value.trim();
  if (!trimmed) {
    return { success: false, error: "Provide an evidence URL." };
  }

  const candidate = URL_SCHEME.test(trimmed) ? trimmed : `https://${trimmed}`;
  let parsed: URL;
  try {
    parsed = new URL(candidate);
  } catch {
    return { success: false, error: "Use a valid evidence URL, for example https://apps.apple.com/us/charts/iphone." };
  }

  if (parsed.protocol !== "https:" && parsed.protocol !== "http:") {
    return { success: false, error: "Evidence URL must start with https:// or http://." };
  }

  const hostname = parsed.hostname.toLowerCase().replace(/^www\./, "");
  if (!hostname) {
    return { success: false, error: "Evidence URL must include a domain." };
  }

  return { success: true, url: parsed.toString(), hostname };
}

export function normalizeEvidenceUrlForDomains(
  value: string,
  allowedDomains: string[],
): EvidenceUrlResult {
  const normalized = normalizeEvidenceUrl(value);
  if (!normalized.success) return normalized;

  const domains = allowedDomains.map(normalizeSourceDomain).filter(Boolean);
  // The v2 contract accepts an allowed domain or any of its subdomains.
  const allowed = domains.some((domain) => normalized.hostname === domain || normalized.hostname.endsWith(`.${domain}`));
  if (domains.length > 0 && !allowed) {
    return {
      success: false,
      error: `Evidence URL must use one of the configured domains: ${domains.join(", ")}.`,
    };
  }

  return normalized;
}

const POST_URL = /^https:\/\/(?:www\.|mobile\.)?(?:x|twitter)\.com\/([A-Za-z0-9_]{1,15})\/status\/(\d+)(?:[/?#].*)?$/i;

/** Check a post permalink for a tweet_proxy oracle before sending (the contract re-checks). */
export function normalizePostUrlForHandle(value: string, handle: string): EvidenceUrlResult {
  const trimmed = value.trim();
  const match = POST_URL.exec(trimmed);
  if (!match) {
    return { success: false, error: "Use a post permalink: https://x.com/<handle>/status/<id>." };
  }
  if (handle && match[1].toLowerCase() !== handle.replace(/^@/, "").toLowerCase()) {
    return { success: false, error: `The post must be by @${handle.replace(/^@/, "")}.` };
  }
  return { success: true, url: trimmed, hostname: new URL(trimmed).hostname };
}

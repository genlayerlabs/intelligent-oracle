// Source helpers: domain normalization the contract applies, deny-list and private hosts.

const URL_SCHEME = /^[a-z][a-z\d+\-.]*:\/\//i;
const IPV4 = /^\d{1,3}(?:\.\d{1,3}){3}$/;
const LOCAL_HOSTS = new Set(["localhost", "0.0.0.0", "127.0.0.1", "::1", "[::1]"]);
const DOMAIN_RE = /^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{1,62}$/;

/** Host without scheme, path, port and a leading `www.`, lowercased (the contract's rule). */
export function normalizeDomain(value: string): string {
  const trimmed = value.trim();
  if (!trimmed) return "";
  const candidate = URL_SCHEME.test(trimmed) ? trimmed : `https://${trimmed}`;
  try {
    return new URL(candidate).hostname.toLowerCase().replace(/^www\./, "");
  } catch {
    return trimmed.toLowerCase().replace(/^https?:\/\//, "").replace(/^www\./, "").split(/[/:?#]/)[0].trim();
  }
}

export function isValidDomain(domain: string): boolean {
  return DOMAIN_RE.test(domain);
}

export function parseHttpUrl(value: string): URL | null {
  try {
    const url = new URL(value.trim());
    return url.protocol === "https:" || url.protocol === "http:" ? url : null;
  } catch {
    return null;
  }
}

export function isPrivateHost(host: string): boolean {
  const h = host.toLowerCase().replace(/^\[|\]$/g, "");
  if (LOCAL_HOSTS.has(h) || h.endsWith(".localhost") || h.endsWith(".local") || h.endsWith(".internal")) return true;
  if (h.includes(":")) return true; // IPv6 literal
  if (IPV4.test(h)) return true; // any IP literal: validators read public names only
  return false;
}

/** The deny-list root that `host` falls under (root or subdomain), if any. */
export function deniedRoot(host: string, denyList: readonly string[]): string | undefined {
  const h = host.toLowerCase().replace(/^www\./, "");
  return denyList.map((d) => d.toLowerCase().replace(/^www\./, "")).find((root) => h === root || h.endsWith(`.${root}`));
}

/** Path depth of a URL ("/" = 0). A homepage rarely carries the settling fact. */
export function urlDepth(url: URL): number {
  return url.pathname.split("/").filter(Boolean).length;
}

function allowedCrossOrigins(): string[] {
  return (process.env.ALLOWED_ORIGINS ?? "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

/**
 * Same-origin calls from this app's own pages are always allowed; a
 * cross-origin caller must be listed in ALLOWED_ORIGINS. A request with no
 * Origin header (a browser sends one on every fetch, cross-origin or not)
 * is neither, and must be checked separately by the caller.
 */
export function isRequestOriginAllowed(request: Request, origin: string): boolean {
  let requestOrigin: string;
  try {
    requestOrigin = new URL(request.url).origin;
  } catch {
    requestOrigin = "";
  }
  if (origin === requestOrigin) return true;
  return allowedCrossOrigins().includes(origin);
}

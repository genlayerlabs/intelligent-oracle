import { getNetworkConfig, isNetworkId } from "@/lib/genlayer-config";
import { isAllowedProxyMethod } from "@/lib/rpc-proxy";

// Same-origin JSON-RPC proxy to a network's GenLayer node RPC. Node RPCs answer no CORS
// preflight, so browser reads (gen_call, receipts, fee policy) come through here. Only
// read-style methods pass: no transaction can be sent through this route.

export const runtime = "nodejs";

const MAX_BODY_BYTES = 512 * 1024;
const UPSTREAM_TIMEOUT_MS = 30_000;

function rpcError(id: unknown, code: number, message: string, status = 200) {
  return Response.json({ jsonrpc: "2.0", id: id ?? null, error: { code, message } }, { status });
}

export async function POST(request: Request, context: { params: Promise<{ network: string }> }) {
  const { network } = await context.params;
  if (!isNetworkId(network)) return rpcError(null, -32602, "Unknown network.", 404);

  const config = getNetworkConfig(network);
  if (!config.readRpcUrl) {
    return rpcError(null, -32000, `No GenLayer node RPC is configured for ${config.label}.`, 503);
  }

  const text = await request.text();
  if (text.length > MAX_BODY_BYTES) return rpcError(null, -32600, "Request too large.", 413);

  let body: unknown;
  try {
    body = JSON.parse(text);
  } catch {
    return rpcError(null, -32700, "Parse error.", 400);
  }

  const calls = Array.isArray(body) ? body : [body];
  for (const call of calls) {
    const method = (call as { method?: unknown })?.method;
    if (!isAllowedProxyMethod(method)) {
      return rpcError((call as { id?: unknown })?.id, -32601, `Method ${String(method)} is not available through this proxy.`, 403);
    }
  }

  try {
    const upstream = await fetch(config.readRpcUrl, {
      method: "POST",
      headers: { "content-type": "application/json", "user-agent": "intelligent-oracle-app" },
      body: text,
      signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
      cache: "no-store",
    });
    const payload = await upstream.text();
    return new Response(payload, {
      status: upstream.status,
      headers: { "content-type": upstream.headers.get("content-type") ?? "application/json" },
    });
  } catch {
    return rpcError(null, -32603, `${config.label} node RPC is unreachable.`, 502);
  }
}

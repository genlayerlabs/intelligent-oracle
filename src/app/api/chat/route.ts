import { createOpenRouter } from "@openrouter/ai-sdk-provider";
import { convertToModelMessages, streamText, tool } from "ai";
import { buildInitialPrompt } from "@/lib/assistant-prompt";
import {
  evaluateOracleConfig,
  oracleConfigCandidateSchema,
} from "@/lib/oracle-config";
import {
  catalogLookup,
  fetchSourcesCatalog,
  formatCatalogForPrompt,
} from "@/lib/sources-catalog";
import type { OracleChatMessage } from "@/lib/types";
import { isRequestOriginAllowed } from "@/lib/request-origin";
import { checkRateLimit } from "@/lib/rate-limit";

export const runtime = "nodejs";
export const maxDuration = 30;

// Requests older than roughly this many requests per window are refused
// before they ever reach OpenRouter. This is a coarse, best-effort cap
// (in-memory, per server instance) meant to bound API spend from a single
// origin/IP, not a precise quota system.
const CHAT_RATE_LIMIT = { windowMs: 60_000, maxRequests: 20 };

function getCorsHeaders(request: Request): Record<string, string> {
  const origin = request.headers.get("origin");
  if (!origin || !isRequestOriginAllowed(request, origin)) return {};

  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    Vary: "Origin",
  };
}

export function OPTIONS(request: Request) {
  return new Response("OK", { headers: getCorsHeaders(request) });
}

export async function POST(request: Request) {
  const corsHeaders = getCorsHeaders(request);

  // Only same-origin calls from this app's own pages, or an explicitly
  // allowlisted cross-origin caller (ALLOWED_ORIGINS), may reach OpenRouter.
  // A request with no Origin header at all (curl, a bot, a server-to-server
  // call) is neither, so it is refused here rather than merely omitted from
  // the CORS response headers below. See .env.example for the intended
  // contract this enforces.
  const origin = request.headers.get("origin");
  if (!origin || !isRequestOriginAllowed(request, origin)) {
    return Response.json(
      { error: "Origin not allowed." },
      { status: 403, headers: corsHeaders },
    );
  }

  const clientId =
    request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || origin;
  if (!checkRateLimit(clientId, CHAT_RATE_LIMIT)) {
    return Response.json(
      { error: "Too many requests. Please try again shortly." },
      { status: 429, headers: corsHeaders },
    );
  }

  const apiKey = process.env.OPENROUTER_API_KEY;
  const model = process.env.OPENROUTER_MODEL || "openai/gpt-5-mini";

  if (!apiKey) {
    return Response.json(
      { error: "OPENROUTER_API_KEY is not configured." },
      { status: 500, headers: corsHeaders },
    );
  }

  const body = (await request.json().catch(() => null)) as { messages?: OracleChatMessage[] } | null;
  if (!Array.isArray(body?.messages)) {
    return Response.json(
      { error: "Request body must include a messages array." },
      { status: 400, headers: corsHeaders },
    );
  }

  const openrouter = createOpenRouter({
    baseURL: process.env.OPENROUTER_BASE_URL || "https://openrouter.ai/api/v1",
    apiKey,
  });

  const resolvedCatalog = await fetchSourcesCatalog();
  const sourcesCatalogBlock = formatCatalogForPrompt(resolvedCatalog);
  // The same catalogue feeds the deterministic draft check, so the agent sees blocked or
  // rerouted hosts as warnings on its own draft (A6/A16).
  const catalog = catalogLookup(resolvedCatalog.catalog);
  const evidenceProxyUrl = process.env.EVIDENCE_PROXY_URL_TEMPLATE;

  const result = streamText({
    model: openrouter.chat(model),
    system: buildInitialPrompt({ sourcesCatalogBlock, evidenceProxyUrl, catalogLookup: catalog }),
    messages: await convertToModelMessages(body.messages),
    maxOutputTokens: 2400,
    providerOptions: {
      openrouter: {
        reasoning: {
          effort: "minimal",
          exclude: true,
        },
      },
    },
    toolChoice: { type: "tool", toolName: "proposeOracleConfig" },
    tools: {
      proposeOracleConfig: tool({
        description:
          "Validate and present the complete market spec. Returns blocking issues (fix them) and lint warnings from the deterministic draft check.",
        inputSchema: oracleConfigCandidateSchema,
        execute: async (candidate) => evaluateOracleConfig(candidate, { catalog }),
      }),
    },
  });

  return result.toUIMessageStreamResponse({
    headers: corsHeaders,
    onError: () => "The assistant could not complete this response.",
  });
}

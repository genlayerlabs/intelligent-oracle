import type { Metadata } from "next";
import type { ReactNode } from "react";
import { ChevronDown, ExternalLink } from "lucide-react";
import { AgentQuickstartTabs } from "@/components/marketing/agent-quickstart-tabs";
import { DocsCodeBlock } from "@/components/marketing/docs-code-block";
import { PublicFooter, PublicHeader } from "@/components/marketing/public-shell";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { SITE_GITHUB_URL } from "@/lib/site-meta";

export const metadata: Metadata = {
  title: "Get started - Intelligent Oracle",
  description:
    "Try the assistant or fork the repo and deploy your own intelligent oracles on GenLayer.",
};

const repoName = SITE_GITHUB_URL.replace(/^https?:\/\/github\.com\//, "").replace(/\.git$/, "").split("/").pop() ?? "intelligent-oracle";

const cloneCommand = `git clone ${SITE_GITHUB_URL}
cd ${repoName}
npm install`;

const envSetupCommand = `cp .env.example .env`;

const runCommand = `npm run dev`;

const deployCommand = `cd scripts
npm install
cp .env.example .env
NETWORK=studionet npm run deploy   # or testnetBradbury / testnetClarke with a funded key`;

const routeMap = `/
/assistant
/explorer
/oracle/[address]
/docs
/api/chat
/api/genlayer-rpc/[network]   # read-only node RPC proxy (gen_call)`;

const envExample = `# Server-only
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=openai/gpt-5-mini
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Optional: default evidence proxy for "post on X" markets
EVIDENCE_PROXY_URL_TEMPLATE=https://proxy.example/api/post?url={url}

# Bundled into the browser build
NEXT_PUBLIC_PRIVY_APP_ID=...
# Optional: defaults come from oracle-meta.json (Bradbury, published factories)
NEXT_PUBLIC_GENLAYER_NETWORK=testnetBradbury    # studionet | testnetBradbury | testnetClarke | localnet
NEXT_PUBLIC_STUDIONET_FACTORY_ADDRESS=0x...     # your own factory, per network
NEXT_PUBLIC_BRADBURY_FACTORY_ADDRESS=0x...
NEXT_PUBLIC_CLARKE_FACTORY_ADDRESS=0x...
NEXT_PUBLIC_BRADBURY_READ_RPC_URL=https://rpc.bradbury.genlayer.com
NEXT_PUBLIC_BRADBURY_SOURCE_CHECK_ADDRESS=0x... # advisory source check in the wizard
NEXT_PUBLIC_PRIVY_CLIENT_ID=...`;

const checkCommands = `npm run check

# Or individually
npm run lint
npm run typecheck
npm run test
npm run build`;

const contractCommands = `python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tests/requirements.txt
python3 intelligent-contracts/build.py
python -m pytest tests/direct -v

genvm-lint check intelligent-contracts/dist/*.py`;

const lintSnippet = `import { lintMarketSpec, formatLintReport } from "@/lib/lint";

const result = lintMarketSpec(spec, { now: new Date() });
// result.errors block creation; result.warnings are settlement risks
console.log(formatLintReport(result));`;

export default function DocsPage() {
  return (
    <div className="min-h-screen bg-[#f1f0f3] text-[#2e2e2e]">
      <PublicHeader active="docs" />

      <main className="mx-auto w-[90%] max-w-[1100px] pb-20 pt-[5.5rem]">
        {/* HERO */}
        <section className="max-w-3xl">
          <h1 className="text-balance text-[clamp(2.75rem,6vw,5.5rem)] font-light leading-[0.98]">
            Get started
          </h1>
          <p className="mt-7 text-xl font-light leading-9 text-black/65">
            This is a reference UI for GenLayer&apos;s intelligent oracles. Draft a prediction market in plain English, with 2 to 64 outcomes, sign it from your wallet, and let validator consensus resolve it against live web evidence or a post on X. It runs on GenLayer Studio and the Bradbury and Clarke testnets. Use it as-is, or fork the repo and ship your own.
          </p>
        </section>

        {/* PRIMARY PATH — Human / Agent tabs */}
        <section className="mt-10 md:mt-12">
          <AgentQuickstartTabs />
        </section>

        {/* SECONDARY PATH — FORK */}
        <section className="mt-24">
          <p className="text-xs font-medium uppercase tracking-[0.22em] text-black/45">
            Build your own
          </p>
          <h2 className="mt-3 text-[clamp(2rem,4vw,3.5rem)] font-medium leading-tight">
            Fork and deploy
          </h2>
          <p className="mt-5 max-w-3xl text-lg font-light leading-8 text-black/65">
            Run the app locally against hosted GenLayer Studio, then deploy your own v2 factory when you&apos;re ready. Studio deploys use a throwaway key; testnets need a funded one.
          </p>

          <ol className="mt-10 flex flex-col gap-8">
            <ForkStep number={1} title="Clone and install">
              <DocsCodeBlock code={cloneCommand} language="bash" title="Terminal" />
            </ForkStep>
            <ForkStep number={2} title="Configure environment">
              <p>
                Copy the example file and fill in your OpenRouter key, Privy app ID, default network and the factory address you&apos;ll deploy in step 4 (or a shared one from oracle-meta.json).
              </p>
              <DocsCodeBlock code={envSetupCommand} language="bash" title="Terminal" />
            </ForkStep>
            <ForkStep number={3} title="Run locally">
              <DocsCodeBlock code={runCommand} language="bash" title="Terminal" />
            </ForkStep>
            <ForkStep number={4} title="Deploy your own factory (optional)">
              <p>
                The factory deploy script is a separate npm package. It publishes a new oracle factory under your control and prints the address to paste into{" "}
                <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">
                  NEXT_PUBLIC_ORACLE_FACTORY_ADDRESS
                </code>
                .
              </p>
              <DocsCodeBlock code={deployCommand} language="bash" title="Terminal" />
            </ForkStep>
          </ol>

          <a
            href={SITE_GITHUB_URL}
            target="_blank"
            rel="noreferrer"
            className="mt-10 inline-flex items-center gap-2 text-sm font-medium text-[#9733fa] hover:text-black"
          >
            View on GitHub
            <ExternalLink className="size-4" aria-hidden />
          </a>
        </section>

        {/* REFERENCE — collapsed */}
        <section className="mt-24">
          <h2 className="text-[clamp(2rem,4vw,3.5rem)] font-medium leading-tight">
            Reference
          </h2>
          <p className="mt-5 max-w-3xl text-lg font-light leading-8 text-black/65">
            Operational details you&apos;ll want once you&apos;re building.
          </p>

          <div className="mt-8 flex flex-col gap-3">
            <RefSection title="Routes">
              <p>The app exposes these routes. Everything lives under one Next.js project.</p>
              <DocsCodeBlock code={routeMap} language="bash" title="Route map" />
            </RefSection>

            <RefSection title="Environment variables">
              <p>
                Server-only values stay private.{" "}
                <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">
                  NEXT_PUBLIC_*
                </code>{" "}
                values are bundled into the browser build.
              </p>
              <DocsCodeBlock code={envExample} language="bash" title=".env" />
            </RefSection>

            <RefSection title="Contract methods the app calls">
              <ul className="ml-5 list-disc space-y-2">
                <li>
                  <strong className="font-medium text-black">Factory</strong> &mdash; <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">create_oracle(kind, params)</code> (returns the oracle address), <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">get_contract_addresses</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">get_oracle</code>
                </li>
                <li>
                  <strong className="font-medium text-black">Oracle</strong> &mdash; <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">resolve_with_attempt(evidence_url, attempt_key)</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">get_dict</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">get_attempt_count</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">get_attempt</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">expire</code>
                </li>
                <li>
                  <strong className="font-medium text-black">Owner</strong> &mdash; <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">announce_void</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">cancel_void</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">execute_void</code>, <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">set_anchor</code> (posts on X)
                </li>
              </ul>
              <p>
                Kinds: {" "}<code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">web</code> (fixed URLs or allowed domains) and <code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">tweet_proxy</code> (one original post, read through an evidence proxy). Statuses: Active, Error (retryable), Resolved and Void (refund). Testnet writes carry fees estimated per call. The full ABI is in{" "}<code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">intelligent-contracts/CONTRACT_API.md</code>.
              </p>
            </RefSection>

            <RefSection title="Writing rules that resolve">
              <p>
                Source failure must map to a refund, never to an outcome. Outcomes must cover every result. Sources must be public, crawled before publishing, and as deep as the answer page. The same deterministic checks run in the wizard and the assistant, and agents can import them. See{" "}<code className="rounded bg-black/5 px-1.5 py-0.5 font-mono text-[0.85em]">docs/rule-writing-guide.md</code> and the market spec schema at{" "}
                <a className="text-[#9733fa] hover:text-black" href="/market-spec.schema.json">/market-spec.schema.json</a>.
              </p>
              <DocsCodeBlock code={lintSnippet} language="ts" title="Draft check" />
            </RefSection>

            <RefSection title="Verification commands">
              <p>
                Front-end checks &mdash; one command runs lint, types, tests, and a production build.
              </p>
              <DocsCodeBlock code={checkCommands} language="bash" title="Front-end" />
              <p>
                Contract tests run against the intelligent contracts directly.
              </p>
              <DocsCodeBlock code={contractCommands} language="bash" title="Contracts" />
            </RefSection>
          </div>
        </section>
      </main>

      <PublicFooter />
    </div>
  );
}

function ForkStep({
  number,
  title,
  children,
}: {
  number: number;
  title: string;
  children: ReactNode;
}) {
  return (
    <li className="grid gap-4 md:grid-cols-[3rem_minmax(0,1fr)]">
      <div className="flex size-12 items-center justify-center rounded-md bg-[#9733fa1a] text-lg font-medium text-[#9733fa]">
        {number}
      </div>
      <div className="flex min-w-0 flex-col gap-4 text-base font-light leading-7 text-black/65">
        <h3 className="text-xl font-medium leading-tight text-black">{title}</h3>
        {children}
      </div>
    </li>
  );
}

function RefSection({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Collapsible className="rounded-md border border-black/10 bg-white/45">
      <CollapsibleTrigger className="group flex w-full items-center justify-between gap-4 px-5 py-4 text-left text-base font-medium text-black">
        {title}
        <ChevronDown
          className="size-4 transition-transform duration-200 group-data-[state=open]:rotate-180"
          aria-hidden
        />
      </CollapsibleTrigger>
      <CollapsibleContent className="flex flex-col gap-4 border-t border-black/10 px-5 py-5 text-sm leading-7 text-black/65">
        {children}
      </CollapsibleContent>
    </Collapsible>
  );
}

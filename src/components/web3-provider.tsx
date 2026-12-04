"use client";

import { PrivyProvider, type ConnectedWallet, type EIP1193Provider } from "@privy-io/react-auth";
import { createConfig, WagmiProvider, type SetActiveWalletForWagmiType } from "@privy-io/wagmi";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { useState } from "react";
import type { Chain } from "viem";
import { http } from "wagmi";
import { createConfig as createWagmiConfig, WagmiProvider as PlainWagmiProvider } from "wagmi";
import {
  getAllNetworkConfigs,
  getDefaultNetworkId,
  getNetworkConfig,
  getPrivyAppId,
  getPrivyClientId,
  walletChainFor,
} from "@/lib/genlayer-config";
import { NetworkProvider } from "@/lib/network-context";
import { PRIVY_WALLET_LIST, PrivyWalletConnectBridge } from "@/lib/use-privy-wallet";

// One wallet chain per chain id. Bradbury and Clarke share GenLayer Chain (same id and chain
// RPC); they differ only in consensus contracts, which genlayer-js picks per network.
const walletChains: Chain[] = [];
for (const network of getAllNetworkConfigs()) {
  if (walletChains.some((chain) => chain.id === network.chainId)) continue;
  walletChains.push(walletChainFor(network) as unknown as Chain);
}
const chainsTuple = walletChains as [Chain, ...Chain[]];
const transports = Object.fromEntries(walletChains.map((chain) => [chain.id, http(chain.rpcUrls.default.http[0])]));
const defaultWalletChain = walletChainFor(getNetworkConfig(getDefaultNetworkId())) as unknown as Chain;

const wagmiConfig = createConfig({ chains: chainsTuple, transports, ssr: true });
const readOnlyWagmiConfig = createWagmiConfig({ chains: chainsTuple, transports, ssr: true });

const setActiveWalletForWagmi: SetActiveWalletForWagmiType = ({ wallets, user }) => {
  const primaryAddress = user?.wallet?.address?.toLowerCase();
  const wallet = primaryAddress
    ? wallets.find((item) => item.address.toLowerCase() === primaryAddress) ?? wallets[0]
    : wallets[0];

  return wallet ? withEventedEthereumProvider(wallet) : undefined;
};

export function Web3Provider({ children }: { children: ReactNode }) {
  const [queryClient] = useState(() => {
    patchWalletProviderEvents();
    return new QueryClient();
  });
  const privyAppId = getPrivyAppId();
  const privyClientId = getPrivyClientId();

  if (!privyAppId) {
    // Read-only mode: no wallet, everything else works.
    return (
      <QueryClientProvider client={queryClient}>
        <PlainWagmiProvider config={readOnlyWagmiConfig}>
          <NetworkProvider>{children}</NetworkProvider>
        </PlainWagmiProvider>
      </QueryClientProvider>
    );
  }

  return (
    <PrivyProvider
      appId={privyAppId}
      clientId={privyClientId}
      config={{
        appearance: {
          accentColor: "#9733fa",
          logo: "/brand/genlayer-mark.svg",
          showWalletLoginFirst: true,
          walletChainType: "ethereum-only",
          walletList: PRIVY_WALLET_LIST,
        },
        defaultChain: defaultWalletChain,
        embeddedWallets: {
          ethereum: {
            createOnLogin: "off",
          },
        },
        loginMethods: ["wallet"],
        supportedChains: walletChains,
      }}
    >
      <QueryClientProvider client={queryClient}>
        <WagmiProvider config={wagmiConfig} setActiveWalletForWagmi={setActiveWalletForWagmi}>
          <PrivyWalletConnectBridge>
            <NetworkProvider>{children}</NetworkProvider>
          </PrivyWalletConnectBridge>
        </WagmiProvider>
      </QueryClientProvider>
    </PrivyProvider>
  );
}

function withEventedEthereumProvider(wallet: ConnectedWallet): ConnectedWallet {
  return new Proxy(wallet, {
    get(target, prop, receiver) {
      if (prop === "getEthereumProvider") {
        return async () => ensureProviderEvents(await target.getEthereumProvider());
      }

      const value = Reflect.get(target, prop, receiver);
      return typeof value === "function" ? value.bind(target) : value;
    },
  });
}

function ensureProviderEvents(provider: EIP1193Provider): EIP1193Provider {
  type ProviderWithEventAliases = EIP1193Provider & {
    addListener?: EIP1193Provider["on"];
    off?: EIP1193Provider["removeListener"];
  };

  const eventProvider = provider as ProviderWithEventAliases;
  const existingOn = eventProvider.on ?? eventProvider.addListener;
  const existingRemoveListener = eventProvider.removeListener ?? eventProvider.off;

  if (typeof eventProvider.on === "function" && typeof eventProvider.removeListener === "function") {
    return provider;
  }

  return new Proxy(provider, {
    get(target, prop, receiver) {
      if (prop === "on" || prop === "addListener") {
        return typeof existingOn === "function" ? existingOn.bind(target) : noopProviderListener;
      }

      if (prop === "removeListener" || prop === "off") {
        return typeof existingRemoveListener === "function"
          ? existingRemoveListener.bind(target)
          : noopProviderListener;
      }

      const value = Reflect.get(target, prop, receiver);
      return typeof value === "function" ? value.bind(target) : value;
    },
  });
}

function noopProviderListener() {}

function patchWalletProviderEvents() {
  if (typeof window === "undefined") {
    return;
  }

  const browserWindow = window as WindowWithEthereum;
  patchMutableProvider(browserWindow.ethereum);

  if (!browserWindow.__intelligentOracleWalletEventPatch) {
    browserWindow.__intelligentOracleWalletEventPatch = true;
    browserWindow.addEventListener("eip6963:announceProvider", (event) => {
      patchMutableProvider((event as Eip6963AnnounceEvent).detail?.provider);
    });
  }

  browserWindow.dispatchEvent(new Event("eip6963:requestProvider"));
}

function patchMutableProvider(provider: MutableEthereumProvider | undefined) {
  if (!provider || typeof provider !== "object") {
    return;
  }

  provider.providers?.forEach(patchMutableProvider);

  setProviderMethod(provider, "on", provider.on ?? provider.addListener ?? noopProviderListener);
  setProviderMethod(
    provider,
    "removeListener",
    provider.removeListener ?? provider.off ?? noopProviderListener,
  );
  setProviderMethod(provider, "addListener", provider.addListener ?? provider.on ?? noopProviderListener);
  setProviderMethod(provider, "off", provider.off ?? provider.removeListener ?? noopProviderListener);
}

function setProviderMethod(
  provider: MutableEthereumProvider,
  method: keyof Pick<MutableEthereumProvider, "on" | "removeListener" | "addListener" | "off">,
  value: NonNullable<MutableEthereumProvider[typeof method]>,
) {
  if (typeof provider[method] === "function") {
    return;
  }

  try {
    provider[method] = value;
  } catch {
    try {
      Object.defineProperty(provider, method, {
        configurable: true,
        value,
      });
    } catch {
      // Some injected wallets expose read-only provider objects. Leave those untouched.
    }
  }
}

type MutableEthereumProvider = Partial<
  Pick<EIP1193Provider, "request">
> & {
  addListener?: ProviderEventMethod;
  off?: ProviderEventMethod;
  on?: ProviderEventMethod;
  removeListener?: ProviderEventMethod;
  providers?: MutableEthereumProvider[];
};

type ProviderEventMethod = (eventName: string, listener: (...args: unknown[]) => void) => unknown;

type Eip6963AnnounceEvent = Event & {
  detail?: {
    provider?: MutableEthereumProvider;
  };
};

type WindowWithEthereum = Window & {
  __intelligentOracleWalletEventPatch?: boolean;
  ethereum?: MutableEthereumProvider;
};

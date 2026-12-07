"use client";

import { useConnectWallet, type WalletListEntry } from "@privy-io/react-auth";
import { createContext, createElement, useCallback, useContext, type ReactNode } from "react";

export const PRIVY_WALLET_LIST: WalletListEntry[] = [
  "metamask",
  "rainbow",
  "detected_ethereum_wallets",
  "wallet_connect_qr",
];

type OpenWallet = (description: string) => void;

// Without a Privy app id the app runs read-only: explorer and oracle pages work, signing
// buttons explain what is missing instead of crashing.
const WalletConnectContext = createContext<OpenWallet>(() => {
  window.alert("Wallet signing is not configured on this deployment (NEXT_PUBLIC_PRIVY_APP_ID is missing). Reading markets still works.");
});

export function PrivyWalletConnectBridge({ children }: { children: ReactNode }) {
  const { connectWallet } = useConnectWallet();
  const open = useCallback<OpenWallet>((description) => {
    connectWallet({ description, walletChainType: "ethereum-only", walletList: PRIVY_WALLET_LIST });
  }, [connectWallet]);
  return createElement(WalletConnectContext.Provider, { value: open }, children);
}

export function useOpenWalletConnection(description = "Connect your wallet to sign oracle transactions.") {
  const open = useContext(WalletConnectContext);
  return useCallback(() => open(description), [open, description]);
}

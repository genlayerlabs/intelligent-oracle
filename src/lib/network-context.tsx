"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import {
  getDefaultNetworkId,
  getNetworkConfig,
  getSelectableNetworks,
  isNetworkId,
  type NetworkConfig,
  type NetworkId,
} from "@/lib/genlayer-config";

const STORAGE_KEY = "io.network";

interface NetworkContextValue {
  network: NetworkConfig;
  networks: NetworkConfig[];
  setNetworkId: (id: NetworkId) => void;
}

const NetworkContext = createContext<NetworkContextValue | null>(null);

/**
 * The selected GenLayer network (W5). Starts on the configured default so server and client
 * render the same, then switches to `?network=` or the stored choice after mount.
 */
export function NetworkProvider({ children }: { children: ReactNode }) {
  const networks = useMemo(() => getSelectableNetworks(), []);
  const [networkId, setNetworkIdState] = useState<NetworkId>(() => getDefaultNetworkId());

  useEffect(() => {
    const fromQuery = new URLSearchParams(window.location.search).get("network");
    const stored = window.localStorage.getItem(STORAGE_KEY);
    const pick = [fromQuery, stored].find((value) => isNetworkId(value) && networks.some((n) => n.id === value));
    if (pick && isNetworkId(pick)) setNetworkIdState(pick);
  }, [networks]);

  const setNetworkId = useCallback((id: NetworkId) => {
    window.localStorage.setItem(STORAGE_KEY, id);
    setNetworkIdState(id);
  }, []);

  const value = useMemo(
    () => ({ network: getNetworkConfig(networkId), networks, setNetworkId }),
    [networkId, networks, setNetworkId],
  );

  return <NetworkContext.Provider value={value}>{children}</NetworkContext.Provider>;
}

export function useNetwork(): NetworkContextValue {
  const value = useContext(NetworkContext);
  if (value) return value;
  // Outside the provider (tests, marketing pages): the default network, no switching.
  const network = getNetworkConfig(getDefaultNetworkId());
  return { network, networks: [network], setNetworkId: () => undefined };
}

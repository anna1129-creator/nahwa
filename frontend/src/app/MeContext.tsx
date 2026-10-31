import { createContext, useContext, useEffect, type ReactNode } from "react";
import { getMe, reportAppOpen } from "../api/endpoints";
import type { Me } from "../api/types";
import { useApi } from "../hooks/useApi";
import { isInstalledApp } from "../lib/installedApp";

interface MeState {
  me: Me | null;
  reloadMe: () => void;
}

const MeContext = createContext<MeState>({ me: null, reloadMe: () => undefined });

export function MeProvider({ children }: { children: ReactNode }) {
  const { data, reload } = useApi(getMe);
  const member = data !== null && data !== undefined && !data.guest;
  useEffect(() => {
    if (member && isInstalledApp()) {
      reportAppOpen().catch(() => undefined);
    }
  }, [member]);
  return <MeContext.Provider value={{ me: data, reloadMe: reload }}>{children}</MeContext.Provider>;
}

export function useMe(): MeState {
  return useContext(MeContext);
}

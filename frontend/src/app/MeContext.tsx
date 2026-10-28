import { createContext, useContext, type ReactNode } from "react";
import { getMe } from "../api/endpoints";
import type { Me } from "../api/types";
import { useApi } from "../hooks/useApi";

interface MeState {
  me: Me | null;
  reloadMe: () => void;
}

const MeContext = createContext<MeState>({ me: null, reloadMe: () => undefined });

export function MeProvider({ children }: { children: ReactNode }) {
  const { data, reload } = useApi(getMe);
  return <MeContext.Provider value={{ me: data, reloadMe: reload }}>{children}</MeContext.Provider>;
}

export function useMe(): MeState {
  return useContext(MeContext);
}

import { useEffect, useState } from "react";
import type { Result } from "../types";
export function useApi<T>(fn: () => Promise<Result<T>>, deps: unknown[]) {
  const [n, setN] = useState(0);
  const [state, set] = useState<{ data?: T; demo?: boolean; error?: string; loading: boolean }>({ loading: true });
  useEffect(() => { let live = true; set(s => ({ ...s, error: undefined, loading: true }));
    fn().then(r => live && set({ data: r.data, demo: r.demo, loading: false })).catch(e => live && set({ error: String(e.message ?? e), loading: false }));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, n]);
  return { ...state, reload: () => setN(x => x + 1) };
}

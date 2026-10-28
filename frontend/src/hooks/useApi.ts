import { useCallback, useEffect, useState } from "react";
import { ApiError } from "../api/client";

export function useApi<T>(load: () => Promise<T>, key: unknown = null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const reload = useCallback(() => {
    load()
      .then((value) => {
        setData(value);
        setError(null);
      })
      .catch((e: unknown) => setError(e instanceof ApiError ? e : new ApiError(0, "잠시 뒤에 다시 해 주세요.")));
  }, [key]);

  useEffect(() => {
    reload();
  }, [reload]);

  return { data, setData, error, reload };
}

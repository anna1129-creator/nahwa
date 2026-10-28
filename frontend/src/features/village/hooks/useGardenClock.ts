import { useEffect, useRef, useState } from "react";
import type { Garden } from "../../../api/types";
import { useNow } from "../../../hooks/useNow";

const WAITING = ["seed", "sprout", "bud"];

// 시간이 지나면 저절로 바뀌는 것들의 남은 초 (자라는 꽃 · 짓는 건물 · 꿀 · 공방 · 새 부탁)
function timers(g: Garden): number[] {
  const left: number[] = [];
  g.plots.forEach((p) => p && WAITING.includes(p.stage) && left.push(p.left));
  g.village.buildings.forEach((b) => {
    if (b.state === "building" || b.state === "upgrading") {
      left.push(b.left);
    }
    if (b.hive && b.hive.left > 0) {
      left.push(b.hive.left);
    }
    if (b.job && b.job.left > 0) {
      left.push(b.job.left);
    }
  });
  g.village.orders.forEach((o) => !o.ready && left.push(o.left));
  return left;
}

// 정원을 받은 뒤 지난 초. 남은 초가 0 이 된 것이 생기면 서버에서 새로 받는다
export function useGardenClock(data: Garden | null, reload: () => void): number {
  const [fetchedAt, setFetchedAt] = useState(() => Date.now());
  const refetching = useRef(false);
  const waits = data ? timers(data) : [];
  const now = useNow(1000, waits.length > 0);
  const passed = Math.floor((now - fetchedAt) / 1000);

  useEffect(() => {
    setFetchedAt(Date.now());
    refetching.current = false;
  }, [data]);

  useEffect(() => {
    if (waits.some((left) => left - passed <= 0) && !refetching.current) {
      refetching.current = true;
      reload();
    }
  }, [passed, data, reload]);

  return passed;
}

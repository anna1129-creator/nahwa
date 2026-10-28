import { useState } from "react";
import type { Garden, GardenEvent } from "../../../api/types";
import { sfx, type SoundName } from "../../../lib/sound";

type LevelEvent = Extract<GardenEvent, { type: "level" }>;
type MoveEvent = Extract<GardenEvent, { type: "movein" }>;

// 정원에서 무엇을 누를 때 쓰는 함수: 소리를 내고, 서버에 보내고, 바뀐 정원으로 바꾼다
export type Act = (sound: SoundName, call: () => Promise<Garden>, close?: boolean) => void;

// 누를 때마다 생기는 일(events)을 모아 두고, 레벨 업 · 이사 창은 하나씩 차례로 보여 준다 (레벨 업이 먼저)
export function useGardenActions(setData: (next: Garden) => void, closeSheet: () => void) {
  const [events, setEvents] = useState<GardenEvent[]>([]);
  const [levels, setLevels] = useState<LevelEvent[]>([]);
  const [moves, setMoves] = useState<MoveEvent[]>([]);

  const act: Act = (sound, call, close = false) => {
    sfx(sound);
    if (close) {
      closeSheet();
    }
    call().then((next) => {
      setData(next);
      setEvents(next.events);
      const ups = next.events.filter((e): e is LevelEvent => e.type === "level");
      const ins = next.events.filter((e): e is MoveEvent => e.type === "movein");
      if (ups.length > 0 || ins.length > 0) {
        sfx("coupon");
        setLevels((queue) => [...queue, ...ups]);
        setMoves((queue) => [...queue, ...ins]);
      }
    });
  };

  return {
    act,
    events,
    levelUp: levels[0],
    moveIn: levels.length === 0 ? moves[0] : undefined,
    nextLevelUp: () => setLevels((queue) => queue.slice(1)),
    nextMoveIn: () => setMoves((queue) => queue.slice(1)),
  };
}

import { useEffect, useRef, useState } from "react";
import type { Order, VillagerId } from "../../../api/types";
import { GlassMon, type Mood } from "../../../components/mascot/GlassMon";
import { glass } from "../../../lib/glass";
import { sfx } from "../../../lib/sound";
import { HOME_NODE, NODES, neighbors } from "../layout";
import { lineFor } from "../talk";

const SPEED = 30; // 한 초에 걷는 px
const SIZE = 46;

interface Walker {
  node: string;
  ms: number;
  flip: boolean;
  walking: boolean;
}

// 이웃 한 명: 길 위의 점에서 점으로 천천히 걷고, 가끔 멈춰 쉰다
function Villager({ who, name, order, onOrder }: { who: VillagerId; name: string; order?: Order; onOrder: () => void }) {
  const [walk, setWalk] = useState<Walker>({ node: HOME_NODE[who], ms: 0, flip: false, walking: false });
  const [say, setSay] = useState<string | null>(null);
  const turn = useRef(0);
  const place = useRef(HOME_NODE[who]);
  const reduce = useRef(typeof window !== "undefined" && window.matchMedia?.("(prefers-reduced-motion: reduce)").matches);

  useEffect(() => {
    if (reduce.current) {
      return;
    }
    let timer = 0;
    const rest = () => {
      timer = window.setTimeout(step, 1500 + Math.random() * 4500);
    };
    const step = () => {
      const options = neighbors(place.current);
      const to = options[Math.floor(Math.random() * options.length)];
      const from = NODES[place.current];
      const dest = NODES[to];
      const ms = (Math.hypot(dest.x - from.x, dest.y - from.y) / SPEED) * 1000;
      place.current = to;
      setWalk({ node: to, ms, flip: dest.x < from.x, walking: true });
      timer = window.setTimeout(() => {
        setWalk((w) => ({ ...w, walking: false }));
        rest();
      }, ms);
    };
    rest();
    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    if (say === null) {
      return;
    }
    const timer = window.setTimeout(() => setSay(null), 3200);
    return () => clearTimeout(timer);
  }, [say]);

  const at = NODES[walk.node];
  const asking = !!order?.ready;
  const mood: Mood = asking ? "hi" : say ? "happy" : "plain";
  const tap = () => {
    sfx(who === "nawa" ? "nawa" : "mon");
    if (asking && say !== null) {
      onOrder();
      return;
    }
    setSay(lineFor(who, order, turn.current));
    turn.current += 1;
  };

  return (
    <div
      className={walk.walking ? "vv walking" : "vv"}
      style={{ transform: `translate(${at.x - SIZE / 2}px, ${at.y - SIZE + 6}px)`, transitionDuration: `${walk.ms}ms`, zIndex: Math.round(at.y) }}
    >
      {say !== null && (
        <button type="button" className={glass("pill", "clear", "vv-say")} onClick={asking ? onOrder : undefined}>
          {say}
          {asking && <b> 보기 ›</b>}
        </button>
      )}
      {asking && say === null && <span className="vv-ask" aria-hidden="true">!</span>}
      <button type="button" className="vv-body" onClick={tap} aria-label={name}>
        <span className={walk.flip ? "vv-flip on" : "vv-flip"}>
          <GlassMon who={who} mood={mood} size={SIZE} flat />
        </span>
      </button>
    </div>
  );
}

interface VillagersProps {
  villagers: { id: VillagerId; name: string }[];
  orders: Order[];
  onOrder: () => void;
}

export function Villagers({ villagers, orders, onOrder }: VillagersProps) {
  return (
    <>
      {villagers.map((v) => (
        <Villager key={v.id} who={v.id} name={v.name} order={orders.find((o) => o.who === v.id && o.ready)} onOrder={onOrder} />
      ))}
    </>
  );
}

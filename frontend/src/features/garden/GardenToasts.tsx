import { useEffect, useRef, useState } from "react";
import type { GardenEvent, SeedKind } from "../../api/types";
import { GlassMon } from "../../components/mascot/GlassMon";
import { withObjectParticle } from "../../lib/format";
import { glass } from "../../lib/glass";
import { bundleText } from "./QuestBoard";

const SHOW_MS = 2600;
const RARE_WORD = { shiny: "빛나는", rainbow: "무지개" } as const;
const RARE_TIMES = { shiny: 2, rainbow: 3 } as const;

export function describe(event: GardenEvent, kinds: SeedKind[]): string | null {
  switch (event.type) {
    case "exp":
      return `경험치 +${event.amount}`;
    case "pest":
      return "벌레가 붙었어요! 톡톡 눌러 쫓아 주세요";
    case "shoo":
      return "벌레를 쫓았어요!";
    case "drop":
      return "벌레가 영양제를 떨어뜨렸어요!";
    case "tonic":
      return "영양제를 줬어요. 쑥 자랐어요!";
    case "pick": {
      const name = kinds.find((k) => k.kind === event.kind)?.name ?? "꽃";
      return event.rare
        ? `✦ ${RARE_WORD[event.rare]} ${name}! 점수 ×${RARE_TIMES[event.rare]} · +${event.points}점`
        : `${name} +${event.points}점`;
    }
    case "reward":
      return `보상: ${bundleText(event.reward)}`;
    case "flower": {
      const name = kinds.find((k) => k.kind === event.kind)?.name ?? "꽃";
      return `창고에 ${name} +${event.count}`;
    }
    case "honey":
      return `꿀 +${event.amount}`;
    case "built":
      return `${event.name} 짓기 시작! 꿀 -${event.spent}`;
    case "upgrading":
      return `${withObjectParticle(event.name)} Lv.${event.level}로 올리는 중`;
    case "opened":
      return event.level > 1 ? `${event.name} Lv.${event.level}!` : `${event.name} 완성!`;
    case "rush":
      return `영양제로 ${event.name} 일을 바로 끝냈어요`;
    case "crafting":
      return `${event.name} 만드는 중…`;
    case "crafted":
      return `${event.name} 완성! 창고에 넣었어요`;
    case "order":
      return `${event.name ? `${event.name}에게 ` : ""}건넸어요! 꿀 +${event.honey}`;
    case "gift":
      return event.item === "seed" ? "덤으로 씨앗 +1" : "덤으로 영양제 +1";
    case "skip":
      return "다른 부탁을 기다려요";
    case "bought":
      return event.item === "plot" ? "밭이 한 칸 넓어졌어요!" : `${event.name} +1 · 꿀 -${event.spent}`;
    case "sold":
      return `${withObjectParticle(event.name)} 팔았어요. 꿀 +${event.honey}`;
    case "decor":
      return `${withObjectParticle(event.name)} 놓았어요`;
    case "cleared":
      return "자리를 비웠어요";
    default:
      return null;
  }
}

interface Toast {
  id: number;
  text: string;
  rare: boolean;
}

// 정원에서 일어난 일을 위에서 잠깐 보여 준다 (레벨 업은 LevelUpSheet 가 따로)
export function GardenToasts({ events, kinds }: { events: GardenEvent[]; kinds: SeedKind[] }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const next = useRef(0);

  useEffect(() => {
    const fresh = events
      .map((e) => ({ text: describe(e, kinds), rare: e.type === "pick" && e.rare !== "" }))
      .filter((t): t is { text: string; rare: boolean } => t.text !== null)
      .map((t) => ({ ...t, id: ++next.current }));
    if (fresh.length === 0) {
      return;
    }
    setToasts((now) => [...now, ...fresh].slice(-4));
    const ids = fresh.map((t) => t.id);
    const timer = window.setTimeout(() => setToasts((now) => now.filter((t) => !ids.includes(t.id))), SHOW_MS);
    return () => clearTimeout(timer);
  }, [events]);

  return (
    <div className="gt-stack" aria-live="polite">
      {toasts.map((t) => <div key={t.id} className={glass("pill", t.rare ? "custard" : "clear", t.rare ? "gt rare" : "gt")}>{t.text}</div>)}
    </div>
  );
}

interface LevelUp {
  level: number;
  title: string;
  rewards: { seeds?: number; tonics?: number };
  unlocked: string[];
}

export function LevelUpSheet({ up, onClose }: { up: LevelUp; onClose: () => void }) {
  return (
    <>
      <div className="g-dim" onClick={onClose} />
      <div className={glass("card", "clear", "lv-pop")} role="dialog" aria-label="레벨 업">
        <div className="lv-burst" aria-hidden="true">{Array.from({ length: 8 }, (_, i) => <i key={i} style={{ transform: `rotate(${i * 45}deg)` }} />)}</div>
        <GlassMon mood="love" size={110} className="bob" />
        <div className="lv-big">레벨 업!</div>
        <div className="lv-name">Lv.{up.level} {up.title}</div>
        <ul className="lv-gifts">
          {up.rewards.seeds ? <li>씨앗 +{up.rewards.seeds}</li> : null}
          {up.rewards.tonics ? <li>영양제 +{up.rewards.tonics}</li> : null}
          {up.unlocked.map((name) => <li key={name} className="new">이제 {withObjectParticle(name)} 심을 수 있어요!</li>)}
        </ul>
        <button type="button" className={glass("pill", "apricot", "save")} onClick={onClose}>좋아요</button>
      </div>
    </>
  );
}

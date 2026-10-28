import type { Garden } from "../../../api/types";
import { Icon } from "../../../components/Icon";
import { GlassMon } from "../../../components/mascot/GlassMon";
import { glass } from "../../../lib/glass";
import "./hud.css";

export type Panel = "orders" | "storage" | "quests" | "coupons" | "dex" | "bouquet";

interface VillageHudProps {
  garden: Garden;
  onPanel: (panel: Panel) => void;
}

function Badge({ n }: { n: number }) {
  return n > 0 ? <b className="vh-badge">{n}</b> : null;
}

// 지도 위에 떠 있는 유리판: 왼쪽 위 정원사 · 오른쪽 위 가진 것 · 오른쪽 단추 줄
export function VillageHud({ garden, onPanel }: VillageHudProps) {
  const { rpg, village } = garden;
  const percent = Math.min(100, Math.round((rpg.exp / rpg.need) * 100));
  const canGive = village.orders.filter((o) => o.can).length;
  const quests = rpg.quests.filter((q) => !q.claimed && q.done >= q.goal).length + (rpg.chest.ready && !rpg.chest.claimed ? 1 : 0);
  const dock: { id: Panel; icon: string; label: string; badge: number }[] = [
    { id: "orders", icon: "v_order", label: "부탁", badge: canGive },
    { id: "storage", icon: "v_box", label: "창고", badge: 0 },
    { id: "quests", icon: "g_chest", label: "퀘스트", badge: quests },
    { id: "coupons", icon: "g_coupon", label: "쿠폰", badge: garden.can_make ? 1 : 0 },
    { id: "dex", icon: "g_rose", label: "도감", badge: 0 },
    { id: "bouquet", icon: garden.picked > 0 ? "g_bucket" : "g_bucket_empty", label: "꽃다발", badge: 0 },
  ];
  return (
    <>
      <div className={glass("pill", "clear", "vh-me")}>
        <span className="vh-mon"><GlassMon mood="happy" size={34} /></span>
        <span className="vh-lv">
          <b>Lv.{rpg.level}</b> {rpg.title}
          <span className="vh-exp" role="progressbar" aria-valuenow={rpg.exp} aria-valuemax={rpg.need}><i style={{ width: `${percent}%` }} /></span>
        </span>
      </div>
      <div className="vh-bag">
        <span className={glass("pill", "clear", "vh-item")}><Icon name="v_honey" size={22} /><b>{village.honey}</b></span>
        <span className={glass("pill", "clear", "vh-item")}><Icon name="g_seed" size={20} /><b>{garden.seeds}</b></span>
        <span className={glass("pill", "clear", "vh-item")}><Icon name="g_tonic" size={18} /><b>{rpg.tonics}</b></span>
      </div>
      {garden.gift > 0 && <div className={glass("pill", "custard", "vh-gift")}>오늘의 씨앗 {garden.gift}개를 받았어요!</div>}
      <nav className="vh-dock" aria-label="마을 메뉴">
        {dock.map((d) => (
          <button key={d.id} type="button" className={glass("circle", "clear", "vh-btn")} onClick={() => onPanel(d.id)}>
            <Icon name={d.icon} size={30} />
            <span>{d.label}</span>
            <Badge n={d.badge} />
          </button>
        ))}
      </nav>
    </>
  );
}

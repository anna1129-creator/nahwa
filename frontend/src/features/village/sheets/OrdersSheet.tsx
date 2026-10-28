import type { Garden, Order } from "../../../api/types";
import { GlassMon } from "../../../components/mascot/GlassMon";
import { clock } from "../../../lib/format";
import { glass } from "../../../lib/glass";
import { Honey, NeedChips } from "./parts";
import { Sheet } from "./Sheet";

const GIFT_WORD = { seed: "씨앗 +1", tonic: "영양제 +1" } as const;

function OrderCard({ o, passed, onDeliver, onSkip }: { o: Order; passed: number; onDeliver: (slot: number) => void; onSkip: (slot: number) => void }) {
  if (!o.ready) {
    const left = Math.max(0, o.left - passed);
    return (
      <div className={glass("card", "clear", "vo wait")}>
        <span className="vo-think">…</span>
        <span className="grow small">{left > 0 ? `새 부탁을 생각하는 중 ${clock(left)}` : "새 부탁이 곧 와요"}</span>
      </div>
    );
  }
  return (
    <div className={glass("card", o.can ? "butter" : "clear", "vo")}>
      <div className="vo-who">
        {o.who && <GlassMon who={o.who} mood={o.can ? "love" : "hi"} size={50} />}
        <b>{o.name}</b>
      </div>
      <div className="grow">
        <NeedChips needs={o.wants} />
        <div className="vo-pay">
          <Honey n={o.honey} /><span>경험치 {o.exp}</span>{o.gift && <span className="vo-gift">덤 {GIFT_WORD[o.gift]}</span>}
        </div>
        <div className="vo-acts">
          <button type="button" className={glass("pill", "apricot", "vs-btn")} disabled={!o.can} onClick={() => onDeliver(o.slot)}>건네기</button>
          <button type="button" className={glass("pill", "clear", "vs-btn light")} onClick={() => onSkip(o.slot)}>다른 부탁</button>
        </div>
      </div>
    </div>
  );
}

// 이웃 부탁 창: 부탁마다 건네기 · 다른 부탁
export function OrdersSheet({ garden, passed, onDeliver, onSkip, onClose }: { garden: Garden; passed: number; onDeliver: (slot: number) => void; onSkip: (slot: number) => void; onClose: () => void }) {
  const { orders, decor } = garden.village;
  return (
    <Sheet title="이웃 부탁" sub={`${orders.filter((o) => o.ready).length}개`} onClose={onClose}>
      <div className="vs-list">
        {orders.map((o) => <OrderCard key={o.slot} o={o} passed={passed} onDeliver={onDeliver} onSkip={onSkip} />)}
      </div>
      <p className="small">
        꽃은 정원에서 따고, 토너 · 크림 · 틴트 · 향수는 꽃 공방에서 만들어요. 이웃 집을 지으면 부탁 칸이 늘어요.
        {decor.bonus > 0 ? ` 마을 아늑함 덕분에 꿀을 ${decor.bonus}% 더 받아요.` : " 꾸미기를 놓으면 부탁 꿀을 더 받아요."}
      </p>
    </Sheet>
  );
}

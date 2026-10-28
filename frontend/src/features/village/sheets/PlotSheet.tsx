import type { Garden } from "../../../api/types";
import { glass } from "../../../lib/glass";
import { Honey } from "./parts";
import { Sheet } from "./Sheet";

// 밭 넓히기
export function PlotSheet({ garden, onBuy, onClose }: { garden: Garden; onBuy: () => void; onClose: () => void }) {
  const { plots, honey } = garden.village;
  const next = plots.next;
  return (
    <Sheet title="밭 넓히기" sub={`${plots.have} / ${plots.max}칸`} onClose={onClose}>
      {next ? (
        <div className="vs-box vs-row">
          <span className="grow">밭 한 칸 더<br /><small>{next.locked ? `정원사 Lv.${next.unlock}부터 넓힐 수 있어요` : honey < next.cost ? `꿀이 ${next.cost - honey} 모자라요` : "바로 넓어져요"}</small></span>
          <button type="button" className={glass("pill", "apricot", "vs-btn big")} disabled={next.locked || honey < next.cost} onClick={onBuy}><Honey n={next.cost} /> 넓히기</button>
        </div>
      ) : <p className="bq-none">밭을 끝까지 넓혔어요!</p>}
      <p className="small">칸이 많을수록 한 번에 많은 꽃을 키울 수 있어요. 씨앗은 씨앗 가게에서도 살 수 있어요.</p>
    </Sheet>
  );
}

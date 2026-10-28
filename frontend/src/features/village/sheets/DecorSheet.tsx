import type { Garden } from "../../../api/types";
import { glass } from "../../../lib/glass";
import { DECOR_ART } from "../layout";
import { Honey } from "./parts";
import { Sheet } from "./Sheet";

// 꾸미기 자리 하나를 눌렀을 때: 놓을 것 고르기 · 치우기
export function DecorSheet({ garden, spot, onPlace, onClear, onClose }: { garden: Garden; spot: number; onPlace: (kind: string) => void; onClear: () => void; onClose: () => void }) {
  const { decor, honey } = garden.village;
  const here = decor.spots[spot];
  return (
    <Sheet title="마을 꾸미기" sub={`아늑함 ${decor.cozy} · 꿀 +${decor.bonus}%`} onClose={onClose}>
      {here?.kind && (
        <div className="vs-box vs-row">
          <img src={`/static/img/${DECOR_ART[here.kind]}.svg`} alt="" height={44} />
          <span className="grow">지금 여기에 <b>{here.name}</b></span>
          <button type="button" className={glass("pill", "clear", "vs-btn light")} onClick={onClear}>치우기</button>
        </div>
      )}
      <div className="vdc-grid">
        {decor.kinds.map((k) => (
          <button key={k.id} type="button" className={glass("tile", "clear", k.locked ? "vdc locked" : "vdc")} disabled={k.locked || honey < k.cost || here?.kind === k.id} onClick={() => onPlace(k.id)}>
            <img src={`/static/img/${DECOR_ART[k.id]}.svg`} alt="" height={46} />
            <span className="vdc-name">{k.name}</span>
            <span className="vdc-meta">{k.locked ? `Lv.${k.unlock}부터` : <><Honey n={k.cost} /> · 아늑함 {k.cozy}</>}</span>
          </button>
        ))}
      </div>
      <p className="small">아늑함 1마다 이웃 부탁 꿀을 1% 더 받아요 (최대 {decor.max}%). 놓으면 경험치도 조금 받아요. 바꾸면 전에 있던 것은 사라져요.</p>
    </Sheet>
  );
}

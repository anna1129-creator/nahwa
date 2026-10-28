import type { Order } from "../../../api/types";
import { GlassMon } from "../../../components/mascot/GlassMon";
import { withSubjectParticle } from "../../../lib/format";
import { glass } from "../../../lib/glass";

// 이웃이 이사 왔을 때 뜨는 창
export function MoveInPop({ who, name, onClose }: { who: Order["who"]; name: string; onClose: () => void }) {
  return (
    <>
      <div className="g-dim" onClick={onClose} />
      <div className={glass("card", "clear", "lv-pop")} role="dialog" aria-label="이사 왔어요">
        <div className="lv-burst" aria-hidden="true">{Array.from({ length: 8 }, (_, i) => <i key={i} style={{ transform: `rotate(${i * 45}deg)` }} />)}</div>
        {who && <GlassMon who={who} mood="love" size={110} className="bob" />}
        <div className="lv-big">이사 왔어요!</div>
        <div className="lv-name">{withSubjectParticle(name)} 마을 친구가 되었어요</div>
        <ul className="lv-gifts"><li>부탁 칸이 하나 늘었어요</li></ul>
        <button type="button" className={glass("pill", "apricot", "save")} onClick={onClose}>반가워요</button>
      </div>
    </>
  );
}

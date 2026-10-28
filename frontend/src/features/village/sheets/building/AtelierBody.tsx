import type { Building, Garden } from "../../../../api/types";
import { Icon } from "../../../../components/Icon";
import { clock } from "../../../../lib/format";
import { glass } from "../../../../lib/glass";
import { itemIcon } from "../../items";
import { NeedChips } from "../parts";

// 꽃 공방: 만드는 중인 것 · 만들 수 있는 것 목록
export function AtelierBody({ b, garden, passed, onCraft, onTake, onRush }: { b: Building; garden: Garden; passed: number; onCraft: (r: string) => void; onTake: () => void; onRush: (k: string) => void }) {
  const job = b.job ? { ...b.job, left: Math.max(0, b.job.left - passed) } : null;
  return (
    <>
      {job && (
        <div className="vs-box">
          <div className="vs-row">
            <Icon name={itemIcon(job.recipe)} size={36} />
            <span className="grow">{job.left > 0 ? <>{job.name} 만드는 중 <b>{clock(job.left)}</b></> : <>{job.name} 다 만들었어요!</>}</span>
            {job.left > 0
              ? <button type="button" className={glass("pill", "sky", "vs-btn")} disabled={garden.rpg.tonics === 0} onClick={() => onRush(b.kind)}><Icon name="g_tonic" size={18} />바로</button>
              : <button type="button" className={glass("pill", "apricot", "vs-btn")} onClick={onTake}>꺼내기</button>}
          </div>
        </div>
      )}
      <div className="vs-list">
        {garden.village.recipes.map((r) => (
          <div key={r.id} className={r.open ? "vs-recipe" : "vs-recipe off"}>
            <Icon name={itemIcon(r.id)} size={40} />
            <div className="grow">
              <div className="vs-name">{r.name} <small>{r.time} · 값 {r.value}</small></div>
              {r.open ? <NeedChips needs={r.needs} /> : <span className="small">공방 Lv.{r.atelier}부터, 재료 꽃을 심을 수 있어야 해요</span>}
            </div>
            {r.open && <button type="button" className={glass("pill", "apricot", "vs-btn")} disabled={!r.can || job !== null} onClick={() => onCraft(r.id)}>만들기</button>}
          </div>
        ))}
      </div>
    </>
  );
}

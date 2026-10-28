import type { Building, Garden } from "../../../../api/types";
import { Icon } from "../../../../components/Icon";
import { GlassMon } from "../../../../components/mascot/GlassMon";
import { clock } from "../../../../lib/format";
import { glass } from "../../../../lib/glass";
import { ART } from "../../layout";
import { LINES } from "../../talk";
import { Honey } from "../parts";
import { Sheet } from "../Sheet";
import { AtelierBody } from "./AtelierBody";
import { HiveBody } from "./HiveBody";
import { ShopBody } from "./ShopBody";

export interface BuildingActions {
  onBuild: (kind: string) => void;
  onUpgrade: (kind: string) => void;
  onRush: (kind: string) => void;
  onOpen: (kind: string) => void;
  onCollect: () => void;
  onCraft: (recipe: string) => void;
  onTake: () => void;
  onBuySeed: () => void;
  onSell: (item: string) => void;
}

interface BuildingSheetProps extends BuildingActions {
  b: Building;
  garden: Garden;
  passed: number;
  onClose: () => void;
}

function short(honey: number, cost: number) {
  return honey < cost ? `꿀이 ${cost - honey} 모자라요` : "";
}

// 건물 창: 짓기 · 레벨 올리기 · 바로 끝내기 · 건물마다 하는 일
export function BuildingSheet(props: BuildingSheetProps) {
  const { b, garden, passed, onClose, onBuild, onUpgrade, onRush, onOpen, onCollect, onCraft, onTake, onBuySeed, onSell } = props;
  const honey = garden.village.honey;
  const left = Math.max(0, b.left - passed);
  const working = (b.state === "building" || b.state === "upgrading") && left > 0;
  const ready = b.state === "ready" || ((b.state === "building" || b.state === "upgrading") && left === 0);
  return (
    <Sheet title={b.name} sub={b.level > 0 ? `Lv.${b.level}` : undefined} onClose={onClose}>
      <div className="vs-hero">
        <img src={`/static/img/${ART[b.kind]}.svg`} alt="" className={b.state === "empty" ? "ghost" : ""} />
        <p>{b.about}</p>
      </div>
      {b.state === "empty" && (
        <div className="vs-box">
          <div className="vs-row">
            <span className="grow">짓는 데 <b>{b.time}</b><br /><small>{b.locked ? `정원사 Lv.${b.unlock}부터 지을 수 있어요` : short(honey, b.cost)}</small></span>
            <button type="button" className={glass("pill", "apricot", "vs-btn big")} disabled={b.locked || honey < b.cost} onClick={() => onBuild(b.kind)}>
              <Honey n={b.cost} /> 짓기
            </button>
          </div>
        </div>
      )}
      {working && (
        <div className="vs-box">
          <div className="vs-row">
            <span className="grow">{b.state === "building" ? "짓는 중" : `Lv.${b.level + 1}로 올리는 중`} <b>{clock(left)}</b></span>
            <button type="button" className={glass("pill", "sky", "vs-btn")} disabled={garden.rpg.tonics === 0} onClick={() => onRush(b.kind)}>
              <Icon name="g_tonic" size={18} />영양제로 바로
            </button>
          </div>
          <span className="vb-bar wide"><i style={{ width: `${b.total ? Math.round(((b.total - left) / b.total) * 100) : 0}%` }} /></span>
        </div>
      )}
      {ready && (
        <button type="button" className={glass("pill", "apricot", "save")} onClick={() => onOpen(b.kind)}>{b.opened ? "레벨 업 열기" : "다 지었어요! 열어 보기"}</button>
      )}
      {b.state === "done" && (
        <>
          {b.kind === "hive" && <HiveBody b={b} passed={passed} onCollect={onCollect} />}
          {b.kind === "atelier" && <AtelierBody b={b} garden={garden} passed={passed} onCraft={onCraft} onTake={onTake} onRush={onRush} />}
          {b.kind === "shop" && <ShopBody garden={garden} onBuySeed={onBuySeed} onSell={onSell} />}
          {b.who && (
            <div className="vs-box vs-row">
              <GlassMon who={b.who} mood="happy" size={58} />
              <span className="grow vs-say">“{LINES[b.who][0]}”</span>
            </div>
          )}
          {b.kind === "fountain" && <p className="vs-effect">물을 줄 때 벌레가 붙을 확률이 <b>{garden.village.effects.pest}%</b>로 줄었어요</p>}
          {b.kind === "greenhouse" && <p className="vs-effect">빛나는 꽃 · 무지개 꽃이 <b>{garden.village.effects.luck}배</b> 더 자주 피어요</p>}
          {b.next && (
            <div className="vs-box vs-row up">
              <span className="grow">Lv.{b.level + 1}로 올리기 <small>{b.next.time} 걸려요{b.job ? " · 공방이 쉬고 있을 때만" : ""}</small></span>
              <button type="button" className={glass("pill", "custard", "vs-btn")} disabled={honey < b.next.cost || b.job !== null} onClick={() => onUpgrade(b.kind)}>
                <Honey n={b.next.cost} /> 올리기
              </button>
            </div>
          )}
        </>
      )}
    </Sheet>
  );
}

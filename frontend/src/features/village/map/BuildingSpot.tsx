import type { Building } from "../../../api/types";
import { Icon } from "../../../components/Icon";
import { glass } from "../../../lib/glass";
import { clock } from "../../../lib/format";
import { ART, SPOTS } from "../layout";

interface BuildingSpotProps {
  b: Building;
  passed: number;
  onTap: (kind: Building["kind"]) => void;
  onOpen: (kind: Building["kind"]) => void;
  onCollect: () => void;
  onTake: () => void;
}

function Timer({ left, total }: { left: number; total: number }) {
  const done = total > 0 ? Math.min(100, Math.round(((total - left) / total) * 100)) : 0;
  return (
    <span className={glass("pill", "clear", "vb-timer")}>
      <span className="vb-time">{clock(Math.max(left, 0))}</span>
      <span className="vb-bar"><i style={{ width: `${done}%` }} /></span>
    </span>
  );
}

// 지도 위 건물 한 채: 빈 터 · 짓는 중 · 다 지음(열기) · 쓰는 중
export function BuildingSpot({ b, passed, onTap, onOpen, onCollect, onTake }: BuildingSpotProps) {
  const box = SPOTS[b.kind];
  const left = Math.max(0, b.left - passed);
  const ready = b.state === "ready" || ((b.state === "building" || b.state === "upgrading") && left === 0);
  const job = b.job ? { ...b.job, left: Math.max(0, b.job.left - passed) } : null;
  const hiveReady = b.hive ? b.hive.ready + (b.hive.left > 0 && b.hive.left - passed <= 0 ? 1 : 0) : 0;

  let tag = null;
  if (b.state === "empty") {
    tag = (
      <span className={glass("pill", b.locked ? "clear" : "custard", "vb-sign")}>
        {b.locked ? <>Lv.{b.unlock}부터</> : <><Icon name="v_honey" size={18} />{b.cost} 짓기</>}
      </span>
    );
  } else if (ready) {
    tag = <span className={glass("pill", "apricot", "vb-sign ready")}>{b.opened ? "레벨 업! 눌러 열기" : "완성! 눌러 열기"}</span>;
  } else if (b.state === "building" || b.state === "upgrading") {
    tag = <Timer left={left} total={b.total} />;
  }

  const tapped = () => (ready ? onOpen(b.kind) : onTap(b.kind));
  return (
    <div className={`vb vb-${b.kind} is-${ready ? "ready" : b.state}`} style={{ left: box.x, top: box.y, width: box.w, height: box.h, zIndex: box.y + box.h }}>
      <button type="button" className="vb-hit" onClick={tapped} aria-label={b.name}>
        <img className="vb-art" src={`/static/img/${ART[b.kind]}.svg`} width={box.w} height={box.h} alt="" draggable={false} />
        {(b.state === "building" || b.state === "upgrading") && !ready && (
          <img className="vb-scaffold" src="/static/img/v_scaffold.svg" width={box.w * 0.9} alt="" draggable={false} />
        )}
        {ready && <span className="vb-spark" aria-hidden="true"><i /><i /><i /><i /></span>}
      </button>
      {tag && <div className="vb-tag">{tag}</div>}
      {b.kind === "hive" && hiveReady > 0 && b.state !== "empty" && (
        <button type="button" className={glass("pill", "custard", "vb-bubble honey")} onClick={onCollect} aria-label="꿀 가져가기">
          <Icon name="v_honey" size={22} />+{hiveReady * (b.hive?.per ?? 0)}
        </button>
      )}
      {b.kind === "atelier" && job && (
        job.left === 0
          ? <button type="button" className={glass("pill", "apricot", "vb-bubble done")} onClick={onTake}><Icon name={`v_${job.recipe}`} size={22} />다 됐어요!</button>
          : <div className="vb-bubble wait"><Timer left={job.left} total={job.total} /></div>
      )}
      {b.level > 1 && b.state !== "empty" && <span className="vb-lv">Lv.{b.level}</span>}
    </div>
  );
}

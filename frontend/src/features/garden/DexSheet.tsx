import type { DexEntry } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface DexSheetProps {
  dex: DexEntry[];
  onClose: () => void;
}

export function DexSheet({ dex, onClose }: DexSheetProps) {
  const found = dex.filter((d) => d.found).length;
  return (
    <>
      <div className="g-dim" onClick={onClose} />
      <div className={glass("card", "clear", "g-sheet")}>
        <i className="g-grab" />
        <div className="g-h3">꽃 도감 <small>{found} / {dex.length}</small></div>
        <p className="small dx-tip">꽃을 뽑을 때 가끔 빛나는 꽃(점수 2배)이나 무지개 꽃(점수 3배)이 나와요.</p>
        <div className="dx-grid">
          {dex.map((d) => (
            <div key={d.kind + d.rare} className={glass("tile", "clear", `dx-cell${d.found ? "" : " unknown"}`)}>
              <span className={d.found && d.rare ? `rare-${d.rare}` : ""}><Icon name={`g_${d.kind}`} size={40} /></span>
              <span className="dx-name">{d.found ? d.name : "???"}</span>
            </div>
          ))}
        </div>
        <p className="small ctr"><a href="#" onClick={(e) => { e.preventDefault(); onClose(); }}>닫기</a></p>
      </div>
    </>
  );
}

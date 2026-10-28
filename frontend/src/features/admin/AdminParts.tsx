import type { AdminBar } from "../../api/types";
import { glass } from "../../lib/glass";

export function Tile({ cap, value, sub }: { cap: string; value: string; sub: string }) {
  return (
    <div className={glass("tile", "clear", "ad-tile")}>
      <div className="ad-cap">{cap}</div>
      <b>{value}</b>
      <div className="ad-cap">{sub}</div>
    </div>
  );
}

// 이름 · 막대 · 개수 한 줄씩. 막대 길이는 전체에서 차지하는 비율
export function Bars({ rows }: { rows: AdminBar[] }) {
  return (
    <div className={glass("card", "clear", "ad-card")}>
      {rows.length === 0 && <div className="ad-row"><span>아직 없어요</span></div>}
      {rows.map((row) => (
        <div key={row.name} className="ad-bar">
          <span>{row.name}</span>
          <div className="ad-track"><div className="ad-fill" style={{ width: `${row.percent}%` }} /></div>
          <b>{row.count}</b>
        </div>
      ))}
    </div>
  );
}

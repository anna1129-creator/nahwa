import type { Garden } from "../../../api/types";
import { glass } from "../../../lib/glass";
import { PlotSpot } from "../../garden/PlotSpot";
import { CELL, FIELD, FIELD_COLS, FIELD_PAD } from "../layout";

interface FieldPlotsProps {
  garden: Garden;
  passed: number;
  onPlant: (slot: number) => void;
  onWater: (slot: number) => void;
  onPick: (slot: number) => void;
  onShoo: (slot: number) => void;
  onTonic: (slot: number) => void;
  onExpand: () => void;
}

function cellAt(index: number) {
  return {
    left: FIELD.x + FIELD_PAD.x + (index % FIELD_COLS) * CELL.w,
    top: FIELD.y + FIELD_PAD.y + Math.floor(index / FIELD_COLS) * CELL.h,
  };
}

// 지도 가운데 밭: 돔 칸들 + 다음에 넓힐 칸
export function FieldPlots({ garden, passed, onPlant, onWater, onPick, onShoo, onTonic, onExpand }: FieldPlotsProps) {
  const next = garden.village.plots.next;
  const count = garden.plots.length;
  return (
    <>
      {garden.plots.map((plot, slot) => (
        <div key={slot} className="vf-cell" style={{ ...cellAt(slot), width: CELL.w, height: CELL.h, zIndex: cellAt(slot).top + CELL.h }}>
          <PlotSpot
            slot={slot}
            plot={plot}
            left={plot ? plot.left - passed : 0}
            seeds={garden.seeds}
            tonics={garden.rpg.tonics}
            kinds={garden.kinds}
            onPlant={onPlant}
            onWater={onWater}
            onPick={onPick}
            onShoo={onShoo}
            onTonic={onTonic}
          />
        </div>
      ))}
      {next && (
        <div className="vf-cell vf-more" style={{ ...cellAt(count), width: CELL.w, height: CELL.h }}>
          <button type="button" className="vf-lot" onClick={onExpand} aria-label="밭 넓히기">
            <span className="vf-plus">+</span>
          </button>
          <span className={glass("pill", next.locked ? "clear" : "custard", "vf-sign")}>{next.locked ? `Lv.${next.unlock}부터` : `밭 넓히기`}</span>
        </div>
      )}
      {Array.from({ length: Math.max(0, 12 - count - (next ? 1 : 0)) }, (_, i) => (
        <div key={`far${i}`} className="vf-cell vf-far" style={{ ...cellAt(count + (next ? 1 : 0) + i), width: CELL.w, height: CELL.h }} aria-hidden="true">
          <span className="vf-soil" />
        </div>
      ))}
    </>
  );
}

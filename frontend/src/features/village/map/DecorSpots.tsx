import type { Village } from "../../../api/types";
import { DECOR_ART, DECOR_SPOTS } from "../layout";

// 꾸미기 자리: 비었으면 +, 놓았으면 그 꾸미기 그림. 누르면 꾸미기 창이 열린다
export function DecorSpots({ village, onSpot }: { village: Village; onSpot: (spot: number) => void }) {
  return (
    <>
      {village.decor.spots.map((s) => {
        const at = DECOR_SPOTS[s.spot];
        if (!at) {
          return null;
        }
        return (
          <button
            key={s.spot}
            type="button"
            className={s.kind ? "vd has" : "vd"}
            style={{ left: at.x, top: at.y, zIndex: at.y }}
            onClick={() => onSpot(s.spot)}
            aria-label={s.kind ? s.name : "꾸미기 자리"}
          >
            {s.kind ? <img src={`/static/img/${DECOR_ART[s.kind]}.svg`} alt="" draggable={false} /> : <span className="vd-plus">+</span>}
          </button>
        );
      })}
    </>
  );
}

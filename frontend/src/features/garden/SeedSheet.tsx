import type { SeedKind } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface SeedSheetProps {
  kinds: SeedKind[];
  onChoose: (kind: string) => void;
  onClose: () => void;
}

export function SeedSheet({ kinds, onChoose, onClose }: SeedSheetProps) {
  return (
    <>
      <div className="g-dim" onClick={onClose} />
      <div className={glass("card", "clear", "g-sheet")}>
        <i className="g-grab" />
        <div className="g-h3">어떤 씨앗을 심을까요?</div>
        <div className="g-seeds">
          {kinds.map((k) => (
            <button key={k.kind} type="button" className={glass("tile", "clear", k.locked ? "g-sd locked" : "g-sd")} disabled={k.locked} onClick={() => onChoose(k.kind)}>
              <Icon name={`g_${k.kind}`} size={40} /><b>{k.name}</b>
              <span>{k.locked ? `정원사 Lv.${k.level}부터 심을 수 있어요` : k.times}</span>
              <em>{k.points}점</em>
            </button>
          ))}
        </div>
        <p className="small">
          단계마다 기다리는 시간이에요. 오래 걸리는 꽃일수록 점수가 높아요.{" "}
          <a href="#" onClick={(e) => { e.preventDefault(); onClose(); }}>닫기</a>
        </p>
      </div>
    </>
  );
}

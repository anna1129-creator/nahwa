import type { Building } from "../../../../api/types";
import { Icon } from "../../../../components/Icon";
import { clock } from "../../../../lib/format";
import { glass } from "../../../../lib/glass";

// 꿀벌집: 모인 꿀 가져가기 · 다음 꿀까지 남은 시간
export function HiveBody({ b, passed, onCollect }: { b: Building; passed: number; onCollect: () => void }) {
  const hive = b.hive;
  if (!hive) {
    return null;
  }
  const full = hive.ready >= hive.cap;
  return (
    <div className="vs-box">
      <div className="vs-row">
        <span className="grow">꿀 <b>{hive.ready}</b> / {hive.cap}번 모였어요 <small>(한 번에 꿀 {hive.per})</small></span>
        <button type="button" className={glass("pill", "custard", "vs-btn")} disabled={hive.ready === 0} onClick={onCollect}>
          <Icon name="v_honey" size={20} />+{hive.ready * hive.per} 가져가기
        </button>
      </div>
      <p className="small">{full ? "꿀이 꽉 찼어요! 가져가야 다시 모아요." : `다음 꿀까지 ${clock(Math.max(0, hive.left - passed))}`}</p>
    </div>
  );
}

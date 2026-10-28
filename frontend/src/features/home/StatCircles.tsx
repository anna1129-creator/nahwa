import type { ReactNode } from "react";
import { Link } from "react-router-dom";
import { useMe } from "../../app/MeContext";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface StatCirclesProps {
  soon: number;
  gone: number;
  count: number;
}

function Empty({ children }: { children: ReactNode }) {
  return <span className="hm-zero"><Icon name="flower" size={30} /><span>{children}</span></span>;
}

function Count({ value, flower }: { value: number; flower: string }) {
  return (
    <span className="hm-count">
      <Icon name={flower} size={34} className="hm-fl" />
      <b className="hm-num">{value}<small>개</small></b>
    </span>
  );
}

function GardenShortcut() {
  const { me } = useMe();
  return (
    <Link className={glass("card", "vanilla", "hm-garden")} to="/garden">
      <span className="hm-stat-l">나화몬 정원</span>
      <span className="hm-dome"><Icon name="g_sprout" size={34} /></span>
      <span className="hm-garden-b">{me ? <>씨앗 <b>{me.seeds}</b>개</> : "꽃 키우러 가기"}<i>›</i></span>
    </Link>
  );
}

export function StatCircles({ soon, gone, count }: StatCirclesProps) {
  let left: ReactNode = <Count value={soon} flower="fl_pink_tilt" />;
  if (count === 0) {
    left = <Empty>화장품을 등록해보세요!</Empty>;
  } else if (soon === 0) {
    left = <Empty>기한 내에 사용 중이에요</Empty>;
  }
  const right = gone === 0 ? <Empty>버릴 화장품이 없어요</Empty> : <Count value={gone} flower="fl_pink_wilt" />;
  return (
    <div className="hm-stats">
      <div className={glass("card", "custard", "hm-stat")}><span className="hm-stat-l">곧 지나요</span>{left}</div>
      <div className={glass("card", "clear", "hm-stat")}><span className="hm-stat-l">지났어요</span>{right}</div>
      <GardenShortcut />
    </div>
  );
}

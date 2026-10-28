import type { Need } from "../../../api/types";
import { Icon } from "../../../components/Icon";
import { itemIcon } from "../items";

// 필요한 것 한 줄: 그림 + 가진 수 / 필요한 수 (모자라면 흐리게)
export function NeedChips({ needs }: { needs: Need[] }) {
  return (
    <span className="vs-needs">
      {needs.map((n) => (
        <span key={n.item} className={n.have >= n.count ? "vs-need ok" : "vs-need"}>
          <Icon name={itemIcon(n.item)} size={24} />
          <span>{n.name}</span>
          <b>{Math.min(n.have, n.count)}/{n.count}</b>
        </span>
      ))}
    </span>
  );
}

// 꿀 그림 + 수
export function Honey({ n }: { n: number }) {
  return <span className="vs-honey"><Icon name="v_honey" size={18} />{n}</span>;
}

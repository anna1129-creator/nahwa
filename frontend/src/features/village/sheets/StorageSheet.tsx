import type { Garden } from "../../../api/types";
import { Icon } from "../../../components/Icon";
import { glass } from "../../../lib/glass";
import { itemIcon } from "../items";
import { Sheet } from "./Sheet";

// 창고: 딴 꽃과 공방에서 만든 것
export function StorageSheet({ garden, onClose }: { garden: Garden; onClose: () => void }) {
  const { items } = garden.village;
  const total = items.reduce((sum, i) => sum + i.count, 0);
  return (
    <Sheet title="창고" sub={`${total}개`} onClose={onClose}>
      {items.length === 0 ? (
        <p className="bq-none">아직 비어 있어요.<br />정원에서 꽃을 따면 여기에 쌓여요.</p>
      ) : (
        <div className="vst-grid">
          {items.map((i) => (
            <div key={i.item} className={glass("tile", i.kind === "product" ? "vanilla" : "clear", "vst-cell")}>
              <Icon name={itemIcon(i.item)} size={44} />
              <span>{i.name}</span>
              <b>{i.count}</b>
            </div>
          ))}
        </div>
      )}
      <p className="small">빛나는 꽃은 2송이, 무지개 꽃은 3송이로 들어와요. 남는 것은 씨앗 가게에서 꿀로 바꿀 수 있어요.</p>
    </Sheet>
  );
}

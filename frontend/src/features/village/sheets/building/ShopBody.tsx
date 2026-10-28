import type { Garden } from "../../../../api/types";
import { Icon } from "../../../../components/Icon";
import { glass } from "../../../../lib/glass";
import { itemIcon } from "../../items";
import { Honey } from "../parts";

// 씨앗 가게: 씨앗 사기 · 창고 물건 팔기
export function ShopBody({ garden, onBuySeed, onSell }: { garden: Garden; onBuySeed: () => void; onSell: (item: string) => void }) {
  const { shop, honey, items } = garden.village;
  return (
    <>
      <div className="vs-box">
        <div className="vs-row">
          <Icon name="g_seed" size={34} />
          <span className="grow">씨앗 1개 <small>오늘 {shop.seed_left}개 더 살 수 있어요</small></span>
          <button type="button" className={glass("pill", "custard", "vs-btn")} disabled={shop.seed_left === 0 || honey < shop.seed_price} onClick={onBuySeed}>
            <Honey n={shop.seed_price} /> 사기
          </button>
        </div>
      </div>
      <div className="vs-sub">창고에 있는 것 팔기</div>
      {items.length === 0 && <p className="small">창고가 비어 있어요. 꽃을 따거나 공방에서 만들면 여기에 쌓여요.</p>}
      <div className="vs-list">
        {items.map((i) => (
          <div key={i.item} className="vs-recipe">
            <Icon name={itemIcon(i.item)} size={36} />
            <span className="grow vs-name">{i.name} <small>{i.count}개</small></span>
            <button type="button" className={glass("pill", "clear", "vs-btn")} onClick={() => onSell(i.item)}>팔기 <Honey n={i.sell} /></button>
          </div>
        ))}
      </div>
    </>
  );
}

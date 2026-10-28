import { buildPlace, buyPlot, buySeed, claimQuest, collectHoney, craftItem, deliverOrder, makeCoupon, makeTicket,
  openPlace, placeDecor, rushPlace, sellItem, skipOrder, takeCraft, upgradePlace } from "../../../api/endpoints";
import type { Garden } from "../../../api/types";
import { BouquetSheet } from "../../garden/BouquetSheet";
import { CouponBox, RewardNote } from "../../garden/CouponBox";
import { DexSheet } from "../../garden/DexSheet";
import { QuestBoard } from "../../garden/QuestBoard";
import type { Panel } from "../hud/VillageHud";
import type { Act } from "../hooks/useGardenActions";
import { BuildingSheet } from "./building/BuildingSheet";
import { DecorSheet } from "./DecorSheet";
import { HomeSheet } from "./HomeSheet";
import { OrdersSheet } from "./OrdersSheet";
import { PlotSheet } from "./PlotSheet";
import { Sheet } from "./Sheet";
import { StorageSheet } from "./StorageSheet";

// 지금 열린 창 (한 번에 하나)
export type Open =
  | { type: "panel"; panel: Panel }
  | { type: "building"; kind: string }
  | { type: "decor"; spot: number }
  | { type: "plot" }
  | { type: "home" }
  | null;

interface VillageSheetsProps {
  garden: Garden;
  open: Open;
  passed: number;
  act: Act;
  onClose: () => void;
}

// 열린 창 하나를 골라 그린다. 창 안에서 누른 것은 act 로 서버에 보낸다
export function VillageSheets({ garden, open, passed, act, onClose }: VillageSheetsProps) {
  if (open === null) {
    return null;
  }
  if (open.type === "building") {
    const b = garden.village.buildings.find((x) => x.kind === open.kind);
    return b ? (
      <BuildingSheet
        b={b}
        garden={garden}
        passed={passed}
        onClose={onClose}
        onBuild={(kind) => act("plant", () => buildPlace(kind), true)}
        onUpgrade={(kind) => act("plant", () => upgradePlace(kind))}
        onRush={(kind) => act("water", () => rushPlace(kind))}
        onOpen={(kind) => act("coupon", () => openPlace(kind), true)}
        onCollect={() => act("pick", collectHoney)}
        onCraft={(recipe) => act("choose", () => craftItem(recipe))}
        onTake={() => act("pick", takeCraft)}
        onBuySeed={() => act("pop", buySeed)}
        onSell={(item) => act("pop", () => sellItem(item))}
      />
    ) : null;
  }
  if (open.type === "decor") {
    return (
      <DecorSheet garden={garden} spot={open.spot} onClose={onClose}
        onPlace={(kind) => act("choose", () => placeDecor(open.spot, kind), true)}
        onClear={() => act("page", () => placeDecor(open.spot, null), true)} />
    );
  }
  if (open.type === "plot") {
    return <PlotSheet garden={garden} onClose={onClose} onBuy={() => act("plant", buyPlot, true)} />;
  }
  if (open.type === "home") {
    return <HomeSheet garden={garden} onClose={onClose} />;
  }
  switch (open.panel) {
    case "orders":
      return (
        <OrdersSheet garden={garden} passed={passed} onClose={onClose}
          onDeliver={(slot) => act("coupon", () => deliverOrder(slot))} onSkip={(slot) => act("page", () => skipOrder(slot))} />
      );
    case "storage":
      return <StorageSheet garden={garden} onClose={onClose} />;
    case "quests":
      return (
        <Sheet title="오늘의 퀘스트" onClose={onClose}>
          <QuestBoard rpg={garden.rpg} onClaim={(id) => act("coupon", () => claimQuest(id))} />
        </Sheet>
      );
    case "coupons":
      return (
        <Sheet title="점수 바꾸기" sub={`${garden.score}점`} onClose={onClose}>
          <RewardNote reward={garden.reward} />
          <CouponBox garden={garden} onCoupon={() => act("coupon", makeCoupon)} onTicket={() => act("coupon", makeTicket)} />
        </Sheet>
      );
    case "dex":
      return <DexSheet dex={garden.rpg.dex} onClose={onClose} />;
    case "bouquet":
      return <BouquetSheet picked={garden.picked} picks={garden.picks} older={garden.older_picks} onClose={onClose} />;
  }
}

import { useRef, useState } from "react";
import { collectHoney, getGarden, giveTonic, openPlace, pickFlower, plantSeed, shooPest, takeCraft, waterPlot } from "../api/endpoints";
import { BackHead } from "../components/layout/BackHead";
import { Page } from "../components/layout/Page";
import { GardenToasts, LevelUpSheet } from "../features/garden/GardenToasts";
import { SeedSheet } from "../features/garden/SeedSheet";
import "../features/garden/garden.css";
import "../features/garden/rpg.css";
import { useGardenActions } from "../features/village/hooks/useGardenActions";
import { useGardenClock } from "../features/village/hooks/useGardenClock";
import { VillageHud } from "../features/village/hud/VillageHud";
import { BuildingSpot } from "../features/village/map/BuildingSpot";
import { FieldPlots } from "../features/village/map/FieldPlots";
import { VillageMap } from "../features/village/map/VillageMap";
import { Villagers } from "../features/village/map/Villagers";
import { MoveInPop } from "../features/village/sheets/MoveInPop";
import { VillageSheets, type Open } from "../features/village/sheets/VillageSheets";
import { useApi } from "../hooks/useApi";
import { useFitHeight } from "../hooks/useFitHeight";

// 나화 마을: 지도 + 지도 위 단추 + 아래에서 올라오는 창들
export default function GardenPage() {
  const { data, setData, reload } = useApi(getGarden);
  const passed = useGardenClock(data, reload);
  const [open, setOpen] = useState<Open>(null);
  const [planting, setPlanting] = useState<number | null>(null);
  const { act, events, levelUp, moveIn, nextLevelUp, nextMoveIn } = useGardenActions(setData, () => setOpen(null));
  const frame = useRef<HTMLDivElement>(null);
  const height = useFitHeight(frame, data !== null);   // 지도는 머리글 아래부터 화면 끝까지 (아래 탭 줄은 지도 위에 뜬다)

  return (
    <Page bodyClass="bgm town">
      <BackHead />
      {data && (
        <>
          <div ref={frame} className="vt" style={{ height }}>
            <VillageMap
              village={data.village}
              onHome={() => setOpen({ type: "home" })}
              onSpot={(spot) => setOpen({ type: "decor", spot })}
              overlay={<VillageHud garden={data} onPanel={(panel) => setOpen({ type: "panel", panel })} />}
            >
              <FieldPlots
                garden={data}
                passed={passed}
                onPlant={setPlanting}
                onWater={(slot) => act("water", () => waterPlot(slot))}
                onPick={(slot) => act("pick", () => pickFlower(slot))}
                onShoo={(slot) => act("pop", () => shooPest(slot))}
                onTonic={(slot) => act("water", () => giveTonic(slot))}
                onExpand={() => setOpen({ type: "plot" })}
              />
              {data.village.buildings.map((b) => (
                <BuildingSpot
                  key={b.kind}
                  b={b}
                  passed={passed}
                  onTap={(kind) => setOpen({ type: "building", kind })}
                  onOpen={(kind) => act("coupon", () => openPlace(kind))}
                  onCollect={() => act("pick", collectHoney)}
                  onTake={() => act("pick", takeCraft)}
                />
              ))}
              <Villagers villagers={data.village.villagers} orders={data.village.orders} onOrder={() => setOpen({ type: "panel", panel: "orders" })} />
            </VillageMap>
          </div>

          <VillageSheets garden={data} open={open} passed={passed} act={act} onClose={() => setOpen(null)} />

          {planting !== null && data.seeds > 0 && data.plots[planting] === null && (
            <SeedSheet
              kinds={data.kinds}
              onClose={() => setPlanting(null)}
              onChoose={(kind) => {
                const slot = planting;
                setPlanting(null);
                act("plant", () => plantSeed(slot, kind));
              }}
            />
          )}
          {levelUp && <LevelUpSheet up={levelUp} onClose={nextLevelUp} />}
          {moveIn && <MoveInPop who={moveIn.who} name={moveIn.name} onClose={nextMoveIn} />}
          <GardenToasts events={events} kinds={data.kinds} />
        </>
      )}
    </Page>
  );
}

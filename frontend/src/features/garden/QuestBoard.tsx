import type { Bundle, GardenRpg } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

export function bundleText(b: Bundle): string {
  const parts: string[] = [];
  if (b.seeds) {
    parts.push(`씨앗 ${b.seeds}`);
  }
  if (b.exp) {
    parts.push(`경험치 ${b.exp}`);
  }
  if (b.tonics) {
    parts.push(`영양제 ${b.tonics}`);
  }
  return parts.join(" · ");
}

interface QuestBoardProps {
  rpg: GardenRpg;
  onClaim: (id: string) => void;
}

function chestText(ready: boolean, claimed: boolean): string {
  if (claimed) {
    return "오늘은 열었어요. 내일 또 만나요!";
  }
  return ready ? "퀘스트를 다 했어요! 열어 보세요" : "네 퀘스트 보상을 다 받으면 열려요";
}

export function QuestBoard({ rpg, onClaim }: QuestBoardProps) {
  const { ready, claimed } = rpg.chest;
  return (
    <section className={glass("card", "clear", "qb")}>
      <div className="qb-h">오늘의 퀘스트</div>
      {rpg.quests.map((q) => (
        <div key={q.id} className={q.claimed ? "qb-row done" : "qb-row"}>
          <div className="grow">
            <div className="qb-l">{q.label}<small>{bundleText(q.reward)}</small></div>
            <div className="qb-bar"><i style={{ width: `${(q.done / q.goal) * 100}%` }} /></div>
          </div>
          {q.claimed && <span className="qb-ok">받았어요</span>}
          {!q.claimed && q.done >= q.goal && <button type="button" className={glass("pill", "apricot", "qb-btn")} onClick={() => onClaim(q.id)}>받기</button>}
          {!q.claimed && q.done < q.goal && <span className="qb-n">{q.done} / {q.goal}</span>}
        </div>
      ))}
      <div className={ready && !claimed ? "qb-chest ready" : "qb-chest"}>
        <Icon name="g_chest" size={50} />
        <div className="grow">보물상자<small>{chestText(ready, claimed)}</small></div>
        {ready && !claimed && <button type="button" className={glass("pill", "custard", "qb-btn")} onClick={() => onClaim("chest")}>열기</button>}
      </div>
    </section>
  );
}

import type { Garden } from "../../../api/types";
import { GlassMon } from "../../../components/mascot/GlassMon";
import { Sheet } from "./Sheet";

// 나화몬 집: 마을에 사는 친구들과 마을 규칙
export function HomeSheet({ garden, onClose }: { garden: Garden; onClose: () => void }) {
  const { village, rules } = garden;
  return (
    <Sheet title="나화몬 집" sub="마을 이야기" onClose={onClose}>
      <div className="vs-box">
        <div className="vhm-people">
          {village.villagers.map((v) => (
            <span key={v.id} className="vhm-p"><GlassMon who={v.id} mood="happy" size={46} /><small>{v.name}</small></span>
          ))}
        </div>
        <p className="small">이웃 집을 지으면 새 친구가 이사 와요. 지금 {village.villagers.length}명이 살고 있어요.</p>
      </div>
      <ul className="vhm-rules">
        <li>씨앗 → 새싹 → 꽃봉오리 → 꽃, 세 단계로 자라요. 단계가 끝나면 물을 주고, 꽃이 피면 뽑아요.</li>
        <li>딴 꽃은 꽃다발 통(점수)과 창고(마을 재료)에 함께 들어가요.</li>
        <li>물을 주면 가끔 벌레가 붙어요({village.effects.pest}%). 톡톡 눌러 쫓아야 다시 물을 주고 뽑을 수 있어요.</li>
        <li>꿀벌집이 꿀을 모으고, 이웃 부탁을 들어주면 꿀을 많이 받아요. 꿀로 건물 · 밭 · 꾸미기를 사요.</li>
        <li>꽃 공방에서 꽃으로 토너 · 크림 · 오일 · 틴트 · 향수를 만들면 더 값진 부탁을 들어줄 수 있어요.</li>
        <li>영양제는 꽃의 지금 단계나 짓기 · 공방 일을 바로 끝내요.</li>
        <li>씨앗은 하루에 한 번 {rules.daily_seeds}개를 받고, 레벨이 오를 때 · 씨앗 가게 · 부탁 덤으로도 받아요.</li>
        <li>점수 {rules.coupon_every}점을 모으면 뽑기 쿠폰이나 테스트 티켓으로 바꿀 수 있어요.</li>
      </ul>
    </Sheet>
  );
}

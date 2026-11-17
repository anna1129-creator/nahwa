import { getSuspects } from "../../api/endpoints";
import { useApi } from "../../hooks/useApi";
import { glass } from "../../lib/glass";
import "./ingredients.css";

// 내 화장대 아래: "안 맞았어요"로 뺀 제품에 자주 있던 성분. 겹친 것이 없으면 아무것도 안 그린다
export function SuspectCard() {
  const { data } = useApi(getSuspects);
  if (!data || data.items.length === 0) {
    return null;
  }
  return (
    <section className={glass("card", "clear", "sus")} aria-labelledby="sus-title">
      <span className="lb" id="sus-title">안 맞았던 제품에 자주 있던 성분</span>
      <ul className="sus-list">
        {data.items.map((item) => (
          <li key={item.name} className="sus-row">
            <b>{item.name}{item.role && item.role !== "기타" && <small className="ing-role">{item.role}</small>}</b>
            <span>안 맞음 {item.bad}/{data.bad_total} · 다 씀 {item.good}/{data.good_total}</span>
          </li>
        ))}
      </ul>
      <p className="sus-note">전성분을 저장한 제품만 비교한 기록이에요. 원인이라고 단정할 수는 없어요.</p>
    </section>
  );
}

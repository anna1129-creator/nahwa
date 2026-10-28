import { Link } from "react-router-dom";
import { getQuizList } from "../api/endpoints";
import { Icon } from "../components/Icon";
import { BackHead } from "../components/layout/BackHead";
import { Page } from "../components/layout/Page";
import "../features/quiz/quiz.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";

export default function QuizListPage() {
  const { data } = useApi(getQuizList);
  return (
    <Page bodyClass="bgm">
      <BackHead title="심리테스트" />
      {data && (
        <>
          {data.first && <div className={glass("pill", "custard", "g-gift")}>처음 오셨네요! 테스트 티켓 1장을 드렸어요</div>}
          <div className={glass("card", "clear", "qz-have")}>
            <Icon name="g_ticket" size={62} />
            <div className="grow">테스트 티켓 <b>{data.tickets}</b>장
              <small>테스트 한 번에 한 장을 써요. 정원에서 {data.coupon_every}점을 모으면 한 장으로 바꿀 수 있어요. <Link to="/garden">정원 가기 ›</Link></small>
            </div>
          </div>
          {data.tests.map((test) => (
            <div key={test.key} className={glass("card", "clear", "qz-test")}>
              <div className="qz-cover">{test.cover.map((name) => <Icon key={name} name={name} size={78} />)}</div>
              <span className={glass("pill", "custard", "qz-tag")}>{test.tag}</span>
              <div className="qz-title">{test.title}</div>
              <div className="small">질문 {test.count}개 · 둘 중 하나를 골라요</div>
              {data.tickets > 0
                ? <Link className={glass("pill", "apricot", "qz-start")} to={`/quiz/${test.key}`}>시작하기 <small>티켓 1장</small></Link>
                : <span className={glass("pill", "clear", "qz-start off")}>티켓이 없어요</span>}
              {test.last && <Link className="qz-last" to={`/quiz/${test.key}/result`}>지난 결과: {test.last.title} ›</Link>}
            </div>
          ))}
          <p className="small">재미로 보는 테스트예요. 고른 답은 저장하지 않아요.</p>
        </>
      )}
    </Page>
  );
}

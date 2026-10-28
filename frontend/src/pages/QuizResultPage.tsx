import { useEffect } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { getQuizResult } from "../api/endpoints";
import { Icon } from "../components/Icon";
import { Oops } from "../components/Oops";
import { BackHead } from "../components/layout/BackHead";
import { Page } from "../components/layout/Page";
import "../features/quiz/quiz.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";
import { sfx } from "../lib/sound";

export default function QuizResultPage() {
  const key = useParams().key ?? "";
  const fresh = useSearchParams()[0].get("new") === "1";
  const { data, error } = useApi(() => getQuizResult(key), key);

  useEffect(() => {
    if (data && fresh) {
      sfx("coupon");
    }
  }, [data, fresh]);

  if (error) {
    return <Oops message={error.message} back="/quiz" />;
  }
  return (
    <Page bodyClass="bgm">
      <BackHead title="나는 어떤 유형?" to="/quiz" label="심리테스트" />
      {data && (
        <>
          <div className={glass("card", "clear", fresh ? "qz-card new" : "qz-card")}>
            <span className={glass("pill", "custard", "qz-tag")}>{data.tag}</span>
            <div className="qz-pic"><Icon name={`q_${data.name}`} size={210} /></div>
            <div className="qz-name">{data.full}</div>
            <div className="qz-one">{data.one}</div>
            <dl>{data.rows.map(([dt, dd]) => <span key={dt} style={{ display: "contents" }}><dt>{dt}</dt><dd>{dd}</dd></span>)}</dl>
            {data.match && (
              <div className="qz-match"><Icon name={`q_${data.match.name}`} size={64} /><div><small>찰떡궁합</small>{data.match.title}</div></div>
            )}
          </div>
          <Link className={glass("pill", "apricot", "go")} to="/quiz">다른 테스트 보기</Link>
          <p className="small qz-more">
            <Link to={`/quiz/${key}`}>다시 하기 (티켓 1장)</Link> · <Link to="/room">나화몬 방으로</Link>
          </p>
        </>
      )}
    </Page>
  );
}

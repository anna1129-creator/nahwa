import { getAdmin } from "../api/endpoints";
import { Oops } from "../components/Oops";
import { Page } from "../components/layout/Page";
import { Bars, Tile } from "../features/admin/AdminParts";
import "../features/admin/admin.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";

// 관리자만 들어오는 숫자 화면 (관리자가 아니면 서버가 없는 화면처럼 404)
export default function AdminPage() {
  const { data, error } = useApi(getAdmin);
  if (error) {
    return <Oops message={error.message} back="/" />;
  }
  return (
    <Page title="관리자">
      {data && (
        <>
          <div className="ad-tiles">
            <Tile cap="오늘 방문" value={`${data.today_visit}명`} sub={`이번 달 ${data.month_visit}명`} />
            <Tile cap="현재 가입자" value={`${data.users}명`} sub="체험 계정 제외" />
            <Tile cap="사진 성공률" value={`${data.rate}%`} sub={`${data.photo_total}번 중 ${data.photo_ok}번`} />
            <Tile cap="오늘 토큰" value={`${data.day_tokens}`} sub={`이번 달 ${data.month_tokens}`} />
          </div>
          <h2 className="sec">사람</h2>
          <div className={glass("card", "clear", "ad-card")}>
            <div className="ad-row"><span>현재 가입자</span><b>{data.users}명</b></div>
            <div className="ad-row"><span>오늘 방문</span><b>{data.today_visit}명</b></div>
            <div className="ad-row"><span>이번 달 방문</span><b>{data.month_visit}명</b></div>
          </div>
          <h2 className="sec">종류별 화장품</h2>
          <Bars rows={data.kinds} />
          <h2 className="sec">삭제한 이유</h2>
          <Bars rows={data.reasons} />
          <h2 className="sec">나화몬 실행 기록</h2>
          <div className="ad-tiles">
            <Tile cap="오늘 대화" value={`${data.agent.total}번`} sub={`실패 ${data.agent.failed}번`} />
            <Tile cap="평균 걸린 시간" value={`${(data.agent.avg_ms / 1000).toFixed(1)}초`} sub="한 번 말할 때" />
            <Tile cap="평균 토큰" value={`${data.agent.avg_tokens.toLocaleString()}개`} sub="한 번 말할 때 (입력 + 출력)" />
          </div>
          <h2 className="sec">오늘 부른 도구</h2>
          <Bars rows={data.agent.tools} />
          <h2 className="sec">실패한 대화</h2>
          <div className={glass("card", "clear", "ad-card")}>
            {data.agent.failures.length === 0 && <div className="ad-row"><span>아직 없어요</span></div>}
            {data.agent.failures.map((row, i) => (
              <div key={i} className="ad-report">
                <div className="ad-cap">{row.created_at} · {(row.ms / 1000).toFixed(1)}초 · {row.rounds}바퀴</div>
                <div>{row.status}{row.error && ` (${row.error})`}</div>
                <div className="ad-cap">{row.tools.length > 0 ? row.tools.join(" → ") : "도구 없음"}</div>
              </div>
            ))}
          </div>
          <h2 className="sec">나화몬 답변 신고</h2>
          <div className={glass("card", "clear", "ad-card")}>
            {data.chat_reports.length === 0 && <div className="ad-row"><span>아직 없어요</span></div>}
            {data.chat_reports.map((row, i) => (
              <div key={i} className="ad-report">
                <div className="ad-cap">{row.created_at}{row.reason && ` · ${row.reason}`}</div>
                <div>물음: {row.question || "(없음)"}</div>
                <div>답: {row.answer}</div>
              </div>
            ))}
          </div>
        </>
      )}
    </Page>
  );
}

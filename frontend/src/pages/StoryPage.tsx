import { Link, useParams } from "react-router-dom";
import { getStory } from "../api/endpoints";
import { Oops } from "../components/Oops";
import { Logo } from "../components/layout/Header";
import { Page } from "../components/layout/Page";
import { StoryPicture, StoryText } from "../features/story/StoryPicture";
import { Cut, Toon } from "../features/story/Toon";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";

export default function StoryPage() {
  const key = useParams().key ?? "";
  const { data, error } = useApi(() => getStory(key), key);
  if (error) {
    return <Oops message={error.message} back="/story" />;
  }
  return (
    <Page bare bodyClass="welcome story bgm">
      <div className="top">
        <Logo />
        <Link className={glass("pill", "clear", "skip")} to="/story">목록</Link>
      </div>
      {data && (
        <Toon key={key}>
          {data.cuts.map((cut, i) => {
            const n = i + 1;
            const last = n === data.cuts.length;
            return (
              <Cut key={n} n={n} total={data.cuts.length} next={!last}>
                {n === 1 && <div className="cap">{data.title}</div>}
                <div className="t-nar"><span><StoryText text={cut.says} /></span></div>
                <div className="pic"><StoryPicture node={cut.picture} /></div>
                {n === 1 && !last && <div className="later">화면을 누르면 다음 컷으로 넘어가요</div>}
                {last && (data.next === null
                  ? <Link className={glass("pill", "apricot", "go")} to="/story">다른 만화 보기</Link>
                  : <><Link className={glass("pill", "apricot", "go")} to={`/story/${data.next}`}>다음 이야기</Link><Link className="later" to="/story">목록으로</Link></>)}
              </Cut>
            );
          })}
        </Toon>
      )}
    </Page>
  );
}

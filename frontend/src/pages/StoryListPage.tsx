import { Link } from "react-router-dom";
import { getEpisodes } from "../api/endpoints";
import { BackHead } from "../components/layout/BackHead";
import { Page } from "../components/layout/Page";
import { StoryPictures } from "../features/story/StoryPicture";
import "../features/story/story.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";

export default function StoryListPage() {
  const { data } = useApi(getEpisodes);
  return (
    <Page bodyClass="bgm">
      <BackHead title="나화 이야기" />
      {data?.episodes.map((ep) => (
        <Link key={ep.key} className="t-ep" to={ep.key === "welcome" ? "/welcome" : `/story/${ep.key}`}>
          <div className={glass("card", "clear", "t-cv")}><StoryPictures nodes={ep.cover} /></div>
          <div className="t-ept"><span className={glass("pill", "custard", "t-epn")}>{ep.number}화</span>{ep.title}</div>
        </Link>
      ))}
    </Page>
  );
}

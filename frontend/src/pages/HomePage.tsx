import { getHome } from "../api/endpoints";
import { Page } from "../components/layout/Page";
import { HomeButtons } from "../features/home/HomeButtons";
import { IosInstall } from "../features/install/IosInstall";
import { HurryTag } from "../features/home/HurryTag";
import { MonNote } from "../features/home/MonNote";
import { StatCircles } from "../features/home/StatCircles";
import "../features/home/home.css";
import { useApi } from "../hooks/useApi";

export default function HomePage() {
  const { data } = useApi(getHome);
  return (
    <Page sun bodyClass="home">
      {data && (
        <>
          <div className="hm-date">{data.today.month}월 {data.today.day}일 {data.today.weekday}요일</div>
          <h1 className="hm-title">오늘의 화장대</h1>
          <IosInstall />
          <MonNote soon={data.soon} />
          <HomeButtons />
          {data.hurry && <HurryTag item={data.hurry} />}
          <StatCircles soon={data.soon} gone={data.gone} count={data.count} />
        </>
      )}
    </Page>
  );
}

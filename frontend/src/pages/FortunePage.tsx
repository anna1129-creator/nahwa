import { getFortune, openAnotherFortune } from "../api/endpoints";
import { Page } from "../components/layout/Page";
import { FortuneJar } from "../features/fortune/FortuneJar";
import { useApi } from "../hooks/useApi";

export default function FortunePage() {
  const { data, setData } = useApi(getFortune);
  return (
    <Page title="오늘의 포춘쿠키">
      {data && <FortuneJar key={data.day} fortune={data} onMore={() => openAnotherFortune().then(setData)} />}
    </Page>
  );
}

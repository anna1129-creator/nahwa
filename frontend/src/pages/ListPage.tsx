import { addSamples, getCosmetics } from "../api/endpoints";
import { useMe } from "../app/MeContext";
import { Page } from "../components/layout/Page";
import { CosmeticCard } from "../features/cosmetics/CosmeticCard";
import { EmptyShelf } from "../features/cosmetics/EmptyShelf";
import { FlowerField } from "../features/cosmetics/FlowerField";
import { SuspectCard } from "../features/ingredients/SuspectCard";
import "../features/cosmetics/list.css";
import { useApi } from "../hooks/useApi";

export default function ListPage() {
  const { data, reload } = useApi(getCosmetics);
  const { me } = useMe();
  if (!data) {
    return <Page title="내 화장대">{null}</Page>;
  }
  if (data.items.length === 0) {
    return (
      <Page title="내 화장대">
        <EmptyShelf guest={!!me?.guest} onSamples={() => addSamples().then(reload)} />
      </Page>
    );
  }
  return (
    <Page title="내 화장대" tab="none" bodyClass="list">
      {data.items.map((item) => <CosmeticCard key={item.id} item={item} />)}
      <SuspectCard />
      <FlowerField stages={data.items.map((item) => item.flower)} />
    </Page>
  );
}

import { useNavigate, useParams } from "react-router-dom";
import { editCosmetic, getCosmetic } from "../api/endpoints";
import { Oops } from "../components/Oops";
import { Page } from "../components/layout/Page";
import { CosmeticForm } from "../features/cosmetics/CosmeticForm";
import { IngredientsPanel } from "../features/ingredients/IngredientsPanel";
import { useApi } from "../hooks/useApi";

export default function EditPage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();
  const { data, error } = useApi(() => getCosmetic(id), id);
  if (error) {
    return <Oops message={error.message} />;
  }
  return (
    <Page title="화장품 수정">
      {data && (
        <CosmeticForm
          initial={{
            brand: data.brand,
            name: data.name,
            open_date: data.open_date,
            category: data.category,
            pao_month: data.pao_month,
            pao_guessed: data.pao_guessed,
          }}
          onSubmit={(input) => editCosmetic(id, input).then(() => navigate("/list"))}
        />
      )}
      {data && <IngredientsPanel id={id} />}
    </Page>
  );
}

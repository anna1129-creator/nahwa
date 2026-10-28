import { useNavigate } from "react-router-dom";
import { addCosmetic } from "../api/endpoints";
import { Page } from "../components/layout/Page";
import { CosmeticForm, EMPTY_FORM } from "../features/cosmetics/CosmeticForm";

export default function AddPage() {
  const navigate = useNavigate();
  return (
    <Page title="화장품 등록">
      <CosmeticForm initial={EMPTY_FORM} onSubmit={(input) => addCosmetic(input).then(() => navigate("/list"))} />
    </Page>
  );
}

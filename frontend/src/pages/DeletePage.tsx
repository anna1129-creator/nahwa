import { Link, useNavigate, useParams } from "react-router-dom";
import { deleteCosmetic, getCosmetic } from "../api/endpoints";
import { Oops } from "../components/Oops";
import { Page } from "../components/layout/Page";
import { Icon } from "../components/Icon";
import "../features/cosmetics/delete.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";
import { withObjectParticle } from "../lib/format";

const REASONS: [string, string][] = [
  ["used_up", "다 썼어요"],
  ["expired", "기한이 지나서"],
  ["not_suitable", "안 맞아서"],
  ["mistake", "잘못 등록했어요"],
];

export default function DeletePage() {
  const id = Number(useParams().id);
  const navigate = useNavigate();
  const { data, error } = useApi(() => getCosmetic(id), id);
  if (error) {
    return <Oops message={error.message} />;
  }
  if (!data) {
    return <Page>{null}</Page>;
  }
  return (
    <Page title={`${withObjectParticle(data.name)} 버릴까요?`}>
      <div className={glass("card", "clear", "dl-item")}>
        <span className={glass("tile", "milk", "dl-ic")}><Icon name={data.icon} size={40} /></span>
        <div className="grow"><div className="brand">{data.brand}</div><div className="name">{data.name}</div></div>
      </div>
      <div className="dl-why">왜 버리나요?</div>
      <div className="dl-reasons">
        {REASONS.map(([reason, label]) => (
          <button key={reason} type="button" className={glass("pill", "clear", "dl-reason")} onClick={() => deleteCosmetic(id, reason).then(() => navigate("/list"))}>{label}</button>
        ))}
      </div>
      <Link className="later" to="/list">취소</Link>
    </Page>
  );
}

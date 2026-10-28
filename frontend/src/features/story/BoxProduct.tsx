import { Icon } from "../../components/Icon";
import { boxDate } from "../../lib/format";

export function BoxProduct({ pao, big = false }: { pao: string; big?: boolean }) {
  return (
    <div className={big ? "prod big" : "prod"}>
      <div className="pname">수분 크림</div>
      <div className="marks"><span className="exp">{boxDate()}<br />까지</span><Icon name={pao} size={34} /></div>
    </div>
  );
}

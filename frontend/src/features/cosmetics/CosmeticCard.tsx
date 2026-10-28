import { Link } from "react-router-dom";
import type { Cosmetic } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";
import { leftText } from "../../lib/format";

export function CosmeticCard({ item }: { item: Cosmetic }) {
  return (
    <article className={glass("card", "clear", "ck")}>
      <span className={glass("tile", "milk", "ck-ic")}><Icon name={item.icon} size={40} /></span>
      <div className="grow">
        <div className="brand">{item.brand}{item.category ? ` · ${item.category}` : ""}</div>
        <div className="name">{item.name}</div>
        <div className="ck-pao">
          <Icon name="pao" size={22} />{item.pao_month}개월
          {item.pao_guessed && <span className={glass("pill", "custard", "ck-guess")}>예상</span>}
        </div>
        <div className="ck-acts">
          <Link className={glass("pill", "clear", "ck-act")} to={`/edit/${item.id}`}>수정</Link>
          <Link className={glass("pill", "clear", "ck-act")} to={`/delete/${item.id}`}>삭제</Link>
        </div>
      </div>
      <div className="ck-rt">
        <Icon name={`fl_pink_${item.flower}`} size={50} />
        <span className={glass("pill", item.hot ? "apricot" : "butter", "pill")}>{leftText(item.left)}</span>
      </div>
    </article>
  );
}

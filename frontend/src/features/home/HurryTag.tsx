import { Link } from "react-router-dom";
import type { Cosmetic } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";
import { stampText } from "../../lib/format";

export function HurryTag({ item }: { item: Cosmetic }) {
  return (
    <Link className={glass("card", "clear", "hm-hurry")} to="/list">
      <span className={glass("circle", "milk", "hm-hurry-ic")}><Icon name={item.icon} size={34} /></span>
      <span className="grow">
        <span className="brand">가장 급해요</span>
        <span className="name">{item.name}</span>
      </span>
      <span className={glass("pill", "apricot", "hm-stamp")}>{stampText(item.left)}</span>
    </Link>
  );
}

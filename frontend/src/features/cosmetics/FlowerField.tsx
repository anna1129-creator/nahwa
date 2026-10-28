import { Link } from "react-router-dom";
import type { Flower } from "../../api/types";
import { Icon } from "../../components/Icon";
import { GlassMon } from "../../components/mascot/GlassMon";
import { glass } from "../../lib/glass";

const FRONT_MAX = 5;
const PER_ROW_FRONT = 6;
const PER_ROW_BACK = 8;
const BACK_MAX = 24;

function backRows(stages: Flower[]): Flower[][] {
  const back = stages.slice(PER_ROW_FRONT, PER_ROW_FRONT + BACK_MAX);
  const rows: Flower[][] = [];
  for (let start = 0; start < back.length; start += PER_ROW_BACK) {
    rows.push(back.slice(start, start + PER_ROW_BACK));
  }
  return rows;
}

export function FlowerField({ stages }: { stages: Flower[] }) {
  const few = stages.length <= FRONT_MAX;
  const rows = few ? [] : backRows(stages);
  const front = few ? stages : stages.slice(0, PER_ROW_FRONT);
  return (
    <div className={glass("card", "clear", "field")}>
      <div className="field-t">내 꽃밭 <small>{stages.length}송이</small></div>
      <div className="field-bed">
        {rows.map((row, line) => (
          <div key={line} className="field-row back">
            {row.map((stage, i) => <Icon key={i} name={`fl_pink_${stage}`} size={28} />)}
          </div>
        ))}
        <div className="field-row">
          {front.map((stage, i) => <Icon key={i} name={`fl_pink_${stage}`} size={few ? 54 : 42} />)}
        </div>
      </div>
      <Link className="field-home" to="/">
        <span className={glass("circle", "custard", "field-mon")}><GlassMon mood="hi" size={50} /></span>
        돌아가기
      </Link>
    </div>
  );
}

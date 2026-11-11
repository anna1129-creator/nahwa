import { useState } from "react";
import { Link } from "react-router-dom";
import type { PhotoRead } from "../../api/types";
import { Note } from "../../components/Note";
import { glass } from "../../lib/glass";

type Field = "brand" | "name";

interface PhonePickerProps {
  lines: string[];
  pao: number | null;
  onDone: (read: PhotoRead) => void;
}

const FIELD_NAME: Record<Field, string> = { brand: "브랜드", name: "제품명" };

// 폰에서 읽은 글자 줄을 눌러 브랜드 · 제품명 칸에 넣는다. 고른 뒤에는 원래 등록 화면으로 넘긴다
export function PhonePicker({ lines, pao, onDone }: PhonePickerProps) {
  const [target, setTarget] = useState<Field>("brand");
  const [picked, setPicked] = useState<Record<Field, string>>({ brand: "", name: "" });

  const pick = (line: string) => {
    setPicked({ ...picked, [target]: line });
    if (target === "brand") {
      setTarget("name");
    }
  };

  return (
    <>
      <Note mood="sweat">서버가 붐벼서 <b>폰에서 직접</b> 읽었어요.<br />칸을 고르고 글자를 눌러 주세요.</Note>
      <div className="ph-targets">
        {(["brand", "name"] as Field[]).map((field) => (
          <button key={field} type="button" className={glass("tile", target === field ? "custard" : "clear", "ph-target")} onClick={() => setTarget(field)}>
            <span className="ph-cap">{FIELD_NAME[field]}</span>
            <span className={picked[field] ? "" : "ph-empty"}>{picked[field] || "눌러서 고르기"}</span>
          </button>
        ))}
      </div>
      <div className="ph-chips">
        {lines.map((line) => (
          <button key={line} type="button" className={glass("pill", "clear", "ph-chip")} onClick={() => pick(line)}>{line}</button>
        ))}
      </div>
      <p className="small ctr">{pao ? `사용기간 ${pao}개월(${pao}M)을 찾았어요.` : "사용기간 숫자는 못 찾았어요. 다음 화면에서 골라 주세요."}</p>
      <button type="button" className={glass("pill", "apricot", "save")}
        onClick={() => onDone({ brand: picked.brand || null, name: picked.name || null, pao_month: pao })}>
        이대로 채우기
      </button>
      <Link className="later" to="/add">직접 입력할게요</Link>
    </>
  );
}

import { useState, type FormEvent } from "react";
import { getCategories } from "../../api/endpoints";
import type { CosmeticInput, FormValues } from "../../api/types";
import { Note } from "../../components/Note";
import { useApi } from "../../hooks/useApi";
import { glass } from "../../lib/glass";
import { todayString } from "../../lib/format";
import { CategoryPicker } from "./CategoryPicker";
import { firstPick, PaoPicker, type PaoPick } from "./PaoPicker";
import "./form.css";

interface CosmeticFormProps {
  initial: FormValues;
  fromPhoto?: boolean;
  onSubmit: (input: CosmeticInput) => Promise<unknown>;
}

export function CosmeticForm({ initial, fromPhoto = false, onSubmit }: CosmeticFormProps) {
  const { data } = useApi(getCategories);
  const [values, setValues] = useState(initial);
  const [pick, setPick] = useState<PaoPick>(firstPick(initial.pao_month, initial.pao_guessed));
  const [month, setMonth] = useState(pick === "guess" || initial.pao_month === null ? "" : String(initial.pao_month));
  const [problem, setProblem] = useState("");
  const [sending, setSending] = useState(false);

  const set = (key: "brand" | "name" | "open_date") => (value: string) => setValues({ ...values, [key]: value });
  const box = (key: "brand" | "name" | "open_date") =>
    fromPhoto && !initial[key] ? { className: "in miss", placeholder: "못 읽었어요. 직접 적어 주세요" } : { className: "in" };

  const choosePick = (next: PaoPick) => {
    setPick(next);
    if (next === "guess") {
      setMonth("");
    } else if (next !== "direct") {
      setMonth(next);
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    if (values.open_date > todayString() && !confirm("개봉일이 오늘 이후 날짜예요. 이대로 저장할까요?")) {
      return;
    }
    setSending(true);
    onSubmit({
      brand: values.brand,
      name: values.name,
      open_date: values.open_date,
      category: values.category,
      pao_month: month === "" ? null : Number(month),
    }).catch((e: Error) => {
      setProblem(e.message);
      setSending(false);
    });
  };

  return (
    <>
      {fromPhoto && (
        <Note mood="happy">사진에서 읽어 왔어요.<br /><b>점선 칸</b>과 틀린 곳만 고쳐 주세요!</Note>
      )}
      <form className="fm" onSubmit={submit}>
        <section className={glass("card", "clear", "fm-sec")}>
          <span className="lb">어떤 종류예요?</span>
          {data && <CategoryPicker groups={data.groups} value={values.category} onChange={(c) => setValues({ ...values, category: c })} />}
        </section>
        <section className={glass("card", "clear", "fm-sec")}>
          <label className="lb" htmlFor="f-brand">브랜드</label>
          <input id="f-brand" value={values.brand} onChange={(e) => set("brand")(e.target.value)} required {...box("brand")} />
          <label className="lb" htmlFor="f-name">제품명</label>
          <input id="f-name" value={values.name} onChange={(e) => set("name")(e.target.value)} required {...box("name")} />
          <label className="lb" htmlFor="f-date">개봉일</label>
          <input id="f-date" type="date" value={values.open_date} onChange={(e) => set("open_date")(e.target.value)} required {...box("open_date")} />
        </section>
        <section className={glass("card", "clear", "fm-sec")}>
          <span className="lb">용기에 어떤 사용기간 표시가 있나요?</span>
          <PaoPicker pick={pick} month={month} onPick={choosePick} onMonth={setMonth} />
        </section>
        {problem && <Note mood="sweat">{problem}</Note>}
        <button type="submit" className={glass("pill", "apricot", "save")} disabled={sending}>저장</button>
      </form>
    </>
  );
}

export const EMPTY_FORM: FormValues = { brand: "", name: "", open_date: "", category: null, pao_month: null, pao_guessed: false };

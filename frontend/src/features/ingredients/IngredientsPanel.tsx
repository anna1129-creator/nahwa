import { useRef, useState, type ChangeEvent } from "react";
import { getIngredients, readIngredientPhoto, saveIngredients } from "../../api/endpoints";
import { ApiError } from "../../api/client";
import { useApi } from "../../hooks/useApi";
import { glass } from "../../lib/glass";
import "./ingredients.css";

type Mode = "view" | "edit";

const PLAIN = new Set(["기타", "용제·베이스"]);

export function roleSummary(names: string[], roles: Record<string, string>): string {
  const counts = new Map<string, number>();
  for (const name of names) {
    const role = roles[name];
    if (role && !PLAIN.has(role)) counts.set(role, (counts.get(role) ?? 0) + 1);
  }
  return [...counts].sort((a, b) => b[1] - a[1]).map(([role, n]) => `${role} ${n}`).join(" · ");
}

function messageOf(e: unknown) {
  return e instanceof ApiError ? e.message : "잠시 뒤에 다시 해 주세요.";
}

export function IngredientsPanel({ id }: { id: number }) {
  const { data, setData } = useApi(() => getIngredients(id), id);
  const [mode, setMode] = useState<Mode>("view");
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState<"" | "reading" | "saving">("");
  const [note, setNote] = useState("");
  const camera = useRef<HTMLInputElement>(null);
  const names = data?.names ?? [];
  const flagged = data?.suspects ?? [];
  const roles = data?.roles ?? {};
  const summary = roleSummary(names, roles);

  const startEdit = (text: string) => {
    setDraft(text);
    setMode("edit");
  };

  const onPhoto = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setBusy("reading");
    setNote("");
    readIngredientPhoto(id, file)
      .then((read) => {
        startEdit(read.names.join(", "));
        setNote(`사진에서 성분 ${read.names.length}개를 읽었어요. 틀린 곳을 고친 뒤 저장해 주세요.`);
      })
      .catch((e: unknown) => setNote(messageOf(e)))
      .finally(() => setBusy(""));
  };

  const save = () => {
    setBusy("saving");
    saveIngredients(id, draft)
      .then((saved) => {
        setData(saved);
        setMode("view");
        const warn = saved.suspects.length ? ` 그중 ${saved.suspects.length}개는 예전에 안 맞았던 제품에 자주 있던 성분이에요.` : "";
        setNote(saved.names.length ? `성분 ${saved.names.length}개를 저장했어요.${warn}` : "전성분을 지웠어요.");
      })
      .catch((e: unknown) => setNote(messageOf(e)))
      .finally(() => setBusy(""));
  };

  return (
    <section className={glass("card", "clear", "ing")} aria-labelledby="ing-title">
      <div className="ing-head">
        <span className="lb" id="ing-title">전성분</span>
        {names.length > 0 && <span className="ing-count">{names.length}개</span>}
      </div>

      {mode === "view" && names.length > 0 && (
        <ul className="ing-chips">
          {names.map((name) => (
            <li key={name} className={flagged.includes(name) ? "ing-chip ing-warn" : "ing-chip"}>
              <span>{name}</span>
              {roles[name] && !PLAIN.has(roles[name]) && <small className="ing-role">{roles[name]}</small>}
            </li>
          ))}
        </ul>
      )}
      {mode === "view" && summary && (
        <p className="ing-summary">{summary}<small> · AI 가 분류한 참고 정보예요</small></p>
      )}
      {mode === "view" && flagged.length > 0 && (
        <p className="ing-flag">예전에 안 맞았던 제품에 자주 있던 성분: {flagged.join(" · ")}<br /><small>진단이 아니라 내 기록에서 겹친 성분이에요.</small></p>
      )}
      {mode === "view" && data && names.length === 0 && (
        <p className="ing-hint">뒷면의 전성분을 찍어 두면, 나화몬이 어떤 성분이 든 화장품인지 찾아 주고 안 맞았던 성분도 알려 줘요.</p>
      )}

      {mode === "edit" && (
        <>
          <label className="ing-hint" htmlFor="ing-text">쉼표나 줄바꿈으로 나눠 적어요. 숫자 사이 쉼표(1,2-헥산다이올)는 그대로 둬요.</label>
          <textarea
            id="ing-text"
            className="in ing-text"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            placeholder="정제수, 글리세린, 나이아신아마이드 …"
          />
        </>
      )}

      <input ref={camera} type="file" accept="image/*" hidden onChange={onPhoto} />
      <div className="ing-actions">
        <button type="button" className={glass("pill", "butter")} disabled={busy !== ""} onClick={() => camera.current?.click()}>
          {busy === "reading" ? "읽는 중…" : "사진으로 읽기"}
        </button>
        {mode === "view" ? (
          <button type="button" className={glass("pill", "clear")} disabled={busy !== ""} onClick={() => startEdit(names.join(", "))}>
            {names.length ? "고치기" : "붙여 넣기"}
          </button>
        ) : (
          <>
            <button type="button" className={glass("pill", "clear")} disabled={busy !== ""} onClick={() => setMode("view")}>취소</button>
            <button type="button" className={glass("pill", "apricot")} disabled={busy !== ""} onClick={save}>
              {busy === "saving" ? "저장 중…" : "저장"}
            </button>
          </>
        )}
      </div>
      {note && <p className="ing-msg" role="status">{note}</p>}
    </section>
  );
}

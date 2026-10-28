import type { ReactNode } from "react";
import { glass } from "../../../lib/glass";
import "./sheets.css";

// 아래에서 올라오는 유리판 (마을의 모든 창이 같은 틀을 쓴다)
export function Sheet({ title, sub, onClose, children }: { title: string; sub?: ReactNode; onClose: () => void; children: ReactNode }) {
  return (
    <>
      <div className="g-dim" onClick={onClose} />
      <div className={glass("card", "clear", "g-sheet vs")} role="dialog" aria-label={title}>
        <i className="g-grab" />
        <div className="vs-head">
          <div className="g-h3">{title}{sub ? <small>{sub}</small> : null}</div>
          <button type="button" className="vs-x" onClick={onClose} aria-label="닫기">×</button>
        </div>
        <div className="vs-body">{children}</div>
      </div>
    </>
  );
}

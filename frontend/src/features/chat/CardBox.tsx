import { glass } from "../../lib/glass";
import type { CardLine } from "./talk";

interface CardBoxProps {
  card: CardLine;
  onConfirm: () => void;
  onCancel: () => void;
}

export function CardBox({ card, onConfirm, onCancel }: CardBoxProps) {
  const tint = card.kind === "delete" ? "apricot" : "butter";
  return (
    <div className={glass("card", tint, "ct-card")}>
      <div className="ct-title">{card.title}</div>
      <ul>
        {card.lines.map((line) => <li key={line}>{line}</li>)}
      </ul>
      {(card.state === "ask" || card.state === "sending") && (
        <div className="ct-btns">
          <button type="button" className={glass("pill", "clear")} onClick={onCancel} disabled={card.state === "sending"}>취소</button>
          <button type="button" className={glass("pill", "custard")} onClick={onConfirm} disabled={card.state === "sending"}>
            {card.state === "sending" ? "하는 중..." : "확인"}
          </button>
        </div>
      )}
      {card.state === "done" && <div className="ct-note">{card.note}</div>}
      {card.state === "cancel" && <div className="ct-note off">취소했어요.</div>}
      {card.state === "fail" && <div className="ct-note off">{card.note}</div>}
    </div>
  );
}

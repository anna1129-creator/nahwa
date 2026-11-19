import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { confirmCard, reportAnswer, sendChat, undoCard } from "../api/endpoints";
import { GlassMon } from "../components/mascot/GlassMon";
import { Page } from "../components/layout/Page";
import { CardBox } from "../features/chat/CardBox";
import "../features/chat/chat.css";
import { HINTS, INTRO, botLine, historyOf, loadTalk, saveTalk, userLine, type CardLine, type TalkLine } from "../features/chat/talk";
import { glass } from "../lib/glass";

const MAX_LENGTH = 300;

export default function ChatPage() {
  const [lines, setLines] = useState<TalkLine[]>(loadTalk);
  const [text, setText] = useState("");
  const [waiting, setWaiting] = useState(false);
  const end = useRef<HTMLDivElement>(null);
  const nextId = () => Math.max(0, ...lines.map((line) => line.id)) + 1;

  useEffect(() => {
    saveTalk(lines);
    end.current?.scrollIntoView({ block: "end", behavior: "smooth" });
  }, [lines, waiting]);

  const send = (message: string) => {
    const said = message.trim();
    if (said === "" || waiting) {
      return;
    }
    const id = nextId();
    const history = historyOf(lines);
    setLines((prev) => [...prev, userLine(id, said)]);
    setText("");
    setWaiting(true);
    sendChat(said, history)
      .then((answer) => setLines((prev) => [...prev, botLine(id + 1, said, answer.reply, answer.cards, false, answer.links ?? [])]))
      .catch((e: Error) => setLines((prev) => [...prev, botLine(id + 1, said, e.message, [], true)]))
      .finally(() => setWaiting(false));
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    send(text);
  };

  const changeCard = (lineId: number, token: string, change: Partial<CardLine>) =>
    setLines((prev) => prev.map((line) => (line.id !== lineId ? line : {
      ...line,
      cards: line.cards.map((card) => (card.token === token ? { ...card, ...change } : card)),
    })));

  const confirm = (lineId: number, card: CardLine) => {
    changeCard(lineId, card.token, { state: "sending" });
    confirmCard(card.token)
      .then((answer) => changeCard(lineId, card.token, { state: "done", note: answer.done, undo: answer.undo }))
      .catch((e: Error) => changeCard(lineId, card.token, { state: "fail", note: e.message }));
  };

  const undo = (lineId: number, card: CardLine) => {
    if (!card.undo) {
      return;
    }
    changeCard(lineId, card.token, { state: "undoing" });
    undoCard(card.undo)
      .then((answer) => changeCard(lineId, card.token, { state: "undone", note: answer.done, undo: undefined }))
      .catch((e: Error) => changeCard(lineId, card.token, { state: "done", note: e.message, undo: undefined }));
  };

  const report = (line: TalkLine) => {
    if (!window.confirm("이 답을 신고할까요? 나화가 읽어 보고 고칠게요.")) {
      return;
    }
    reportAnswer(line.question, line.text)
      .then(() => setLines((prev) => prev.map((one) => (one.id === line.id ? { ...one, reported: true } : one))))
      .catch((e: Error) => window.alert(e.message));
  };

  const clear = () => {
    if (window.confirm("지금까지 나눈 이야기를 지울까요?")) {
      setLines([INTRO]);
    }
  };

  return (
    <Page title="나화몬에게 말하기">
      <div className="ct-list">
        {lines.map((line) => (line.role === "user" ? (
          <div key={line.id} className="ct-row me">
            <div className={glass("card", "apricot", "ct-bubble")}>{line.text}</div>
          </div>
        ) : (
          <div key={line.id} className="ct-bot">
            <div className="ct-row">
              <GlassMon size={40} mood={line.failed ? "sweat" : "hi"} className="ct-mon" />
              <div className={glass("card", "clear", "ct-bubble")}>{line.text}</div>
            </div>
            {line.links.length > 0 && (
              <div className="ct-links">
                {line.links.map((link) => (
                  <Link key={link.to} className={glass("pill", "custard", "ct-link")} to={link.to}>{link.label} 가기 ›</Link>
                ))}
              </div>
            )}
            {line.cards.map((card) => (
              <CardBox key={card.token} card={card} onConfirm={() => confirm(line.id, card)}
                onCancel={() => changeCard(line.id, card.token, { state: "cancel" })} onUndo={() => undo(line.id, card)} />
            ))}
            {!line.intro && !line.failed && (
              <button type="button" className="ct-report" onClick={() => report(line)} disabled={line.reported}>
                {line.reported ? "신고했어요" : "이 답 신고하기"}
              </button>
            )}
          </div>
        )))}
        {waiting && (
          <div className="ct-row ct-wait">
            <GlassMon size={40} mood="plain" className="ct-mon bob" />
            <div className={glass("card", "clear", "ct-bubble")}>생각하고 있어요...</div>
          </div>
        )}
        <div ref={end} />
      </div>
      {lines.length === 1 && (
        <div className="ct-hints">
          {HINTS.map((hint) => (
            <button key={hint} type="button" className={glass("pill", "clear", "ct-hint")} onClick={() => send(hint)}>{hint}</button>
          ))}
        </div>
      )}
      <form className="ct-form" onSubmit={submit}>
        <input className="in" value={text} maxLength={MAX_LENGTH} placeholder="나화몬에게 말하기" onChange={(event) => setText(event.target.value)} disabled={waiting} />
        <button type="submit" className={glass("pill", "apricot", "ct-send")} disabled={waiting || text.trim() === ""}>보내기</button>
      </form>
      <p className="small ct-foot">
        나화몬은 Gemini로 답해요. 틀릴 수 있으니 확인 창을 꼭 살펴봐 주세요. 이름이나 연락처 같은 개인 정보는 적지 말아 주세요.
        {lines.length > 1 && <> <button type="button" className="ct-clear" onClick={clear}>이야기 지우기</button></>}
      </p>
    </Page>
  );
}

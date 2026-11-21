import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { finishQuiz, getQuiz } from "../api/endpoints";
import { GlassMon } from "../components/mascot/GlassMon";
import { Logo } from "../components/layout/Header";
import { Page } from "../components/layout/Page";
import "../features/quiz/quiz.css";
import "../features/story/story.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";
import { sfx } from "../lib/sound";

const NEXT_AFTER = 700;
const SEND_AFTER = 1200;

export default function QuizPlayPage() {
  const key = useParams().key ?? "";
  const navigate = useNavigate();
  const { data, error } = useApi(() => getQuiz(key), key);
  const [answers, setAnswers] = useState("");
  const [shown, setShown] = useState(0);
  const [finishing, setFinishing] = useState(false);
  const busy = useRef(false);
  const timers = useRef<number[]>([]);

  useEffect(() => () => timers.current.forEach((t) => clearTimeout(t)), []);

  useEffect(() => {
    if (error || (data && data.tickets < 1)) {
      navigate("/quiz", { replace: true });
    }
  }, [data, error, navigate]);

  if (!data) {
    return <Page bare bodyClass="welcome bgm">{null}</Page>;
  }
  const total = data.questions.length;

  const choose = (value: "A" | "B") => {
    if (busy.current) {
      return;
    }
    busy.current = true;
    sfx("choose");
    const next = answers + value;
    setAnswers(next);
    timers.current.push(window.setTimeout(() => {
      if (next.length === total) {
        setFinishing(true);
        timers.current.push(window.setTimeout(() => {
          finishQuiz(key, next)
            .then(() => navigate(`/quiz/${key}/result?new=1`, { replace: true }))
            .catch(() => navigate("/quiz", { replace: true }));
        }, SEND_AFTER));
        return;
      }
      setShown(next.length);
      busy.current = false;
    }, NEXT_AFTER));
  };

  const percent = (answers.length / total) * 100;
  return (
    <Page bare bodyClass="welcome bgm">
      <div className="top">
        <Logo />
        <Link className={glass("pill", "clear", "skip")} to="/quiz">그만하기</Link>
      </div>
      <div className={finishing ? "qz finish" : "qz"}>
        <div className="qz-head"><span className={glass("pill", "custard", "qz-tag")}>{data.tag}</span> {data.title}</div>
        <div className="qz-bar">
          <i style={{ width: `${percent}%` }} />
          <span className="qz-walk" style={{ left: `${percent}%` }}><GlassMon size={40} /></span>
        </div>
        {data.questions.map((q, i) => {
          const classes = [glass("card", "clear", "qz-q")];
          if (i === shown) {
            classes.push("on");
          }
          if (i < answers.length) {
            classes.push("done");
          }
          return (
            <section key={i} className={classes.join(" ")}>
              <div className="qz-no">Q{i + 1}<small> / {total}</small></div>
              <div className="qz-ask">{q.ask}</div>
              {(["A", "B"] as const).map((v) => (
                <button key={v} type="button" className={glass("tile", answers[i] === v ? "apricot" : "clear", answers[i] === v ? "qz-pick picked" : "qz-pick")} onClick={() => choose(v)}>
                  <b>{v}</b><span>{v === "A" ? q.a : q.b}</span>
                </button>
              ))}
            </section>
          );
        })}
        <div className="qz-wait"><GlassMon mood="happy" size={130} /><div>결과를 준비하고 있어요…</div></div>
      </div>
    </Page>
  );
}

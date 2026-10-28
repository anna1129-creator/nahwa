import { useEffect, useRef, useState, type PointerEvent } from "react";
import { Link } from "react-router-dom";
import type { Fortune } from "../../api/types";
import { GlassMon } from "../../components/mascot/GlassMon";
import { glass } from "../../lib/glass";
import { readLocal, writeLocal } from "../../lib/safeStorage";
import { sfx } from "../../lib/sound";
import "./fortune.css";

const OPENED_KEY = "fortune-opened";

type Step = "closed" | "out" | "cracked" | "open";

interface FortuneJarProps {
  fortune: Fortune;
  onMore: () => void;
}

export function FortuneJar({ fortune, onMore }: FortuneJarProps) {
  const [already] = useState(() => readLocal(OPENED_KEY) === fortune.day);
  const [step, setStep] = useState<Step>(already ? "open" : "closed");
  const [shake, setShake] = useState(false);
  const [pull, setPull] = useState<number | null>(null);
  const startY = useRef<number | null>(null);
  const timers = useRef<number[]>([]);

  useEffect(() => () => timers.current.forEach((t) => clearTimeout(t)), []);

  const takeOut = () => {
    if (step !== "closed") {
      return;
    }
    setStep("out");
    sfx("pop");
  };

  const crack = () => {
    if (step === "cracked" || step === "open") {
      return;
    }
    setShake(true);
    timers.current.push(window.setTimeout(() => {
      setShake(false);
      setStep("cracked");
      sfx("crack");
    }, 450));
    timers.current.push(window.setTimeout(() => {
      setStep("open");
      sfx("open");
    }, 800));
    writeLocal(OPENED_KEY, fortune.day);
  };

  const down = (event: PointerEvent<HTMLDivElement>) => {
    startY.current = event.clientY;
    event.currentTarget.setPointerCapture(event.pointerId);
    setPull(0);
  };
  const move = (event: PointerEvent<HTMLDivElement>) => {
    if (startY.current !== null) {
      setPull(Math.max(0, Math.min(150, event.clientY - startY.current)));
    }
  };
  const up = (event: PointerEvent<HTMLDivElement>) => {
    const dy = startY.current === null ? 0 : event.clientY - startY.current;
    startY.current = null;
    setPull(null);
    if (dy > 90 || dy < 5) {
      crack();
    }
  };

  const classes = ["fc-stage"];
  if (already) {
    classes.push("fc-skip");
  }
  if (step !== "closed") {
    classes.push("s1");
  }
  if (step === "cracked" || step === "open") {
    classes.push("s3");
  }
  if (step === "open") {
    classes.push("s4");
  }

  let hint = fortune.extra ? "쿠폰으로 하나 더! 병을 눌러 보세요" : "병을 눌러 쿠키를 하나 꺼내 보세요";
  if (step === "out") {
    hint = "쪽지를 아래로 당겨 보세요";
  } else if (step !== "closed") {
    hint = "";
  }

  return (
    <>
      <div className="fc-hint">{hint && <span className={glass("pill", "clear", "fc-hint-p")}>{hint}</span>}</div>
      <div className={classes.join(" ")}>
        <div className="fc-jar" onClick={takeOut}>
          <img className="fc-top" src="/static/img/fc_cookie.svg" alt="" />
          <img className="fc-glass" src="/static/img/fc_jar.svg" alt="" />
          <img className="fc-lid" src="/static/img/fc_lid.svg" alt="" />
        </div>
        <div className={shake ? "fc-cookie fc-shake" : "fc-cookie"} onClick={crack}>
          <div className="fc-half l"><img src="/static/img/fc_cookie.svg" alt="" /></div>
          <div className="fc-half r"><img src="/static/img/fc_cookie.svg" alt="" /></div>
        </div>
        <div
          className={pull === null ? "fc-tail" : "fc-tail dragging"}
          style={pull === null ? undefined : { height: 44 + pull }}
          onPointerDown={down}
          onPointerMove={move}
          onPointerUp={up}
        />
        <span className="fc-crumb c1" /><span className="fc-crumb c2" /><span className="fc-crumb c3" />
        <div className={glass("card", "clear", "fc-slip")}><p>{fortune.say}</p></div>
        <div className="fc-bye"><GlassMon mood="hi" size={64} /><span>하루에 하나씩,<br />내일 또 만나요!</span></div>
        <div className="fc-more">
          {fortune.coupons > 0
            ? <button type="button" className={glass("pill", "apricot", "fc-btn")} onClick={onMore}>뽑기 쿠폰으로 하나 더 열기 ({fortune.coupons}장)</button>
            : <p className="small">나화몬 정원에서 100점을 모으면 뽑기 쿠폰으로 바꿀 수 있어요. <Link to="/garden">정원 가기</Link></p>}
        </div>
      </div>
    </>
  );
}

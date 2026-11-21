import { useState, type ReactNode } from "react";
import { GlassMon } from "../../components/mascot/GlassMon";
import { glass } from "../../lib/glass";

const TIPS: ReactNode[] = [
  <><b>알고 있었나요?</b><br />유통기한 안에만 쓰면 된다고 생각하셨나요?</>,
  <>화장품은 <b>개봉한 날</b>부터 사용 가능 기간이 정해져요!</>,
  <>용기에 있는 <b>표시(6M, 12M)</b>만큼만 사용해야 해요.</>,
];

function Dots({ step }: { step: number }) {
  return (
    <span className="hm-dots" aria-hidden="true">
      {TIPS.map((_, i) => <i key={i} className={i + 1 === step ? "on" : ""} />)}
    </span>
  );
}

export function MonNote({ soon }: { soon: number }) {
  const [step, setStep] = useState(0);
  const first = soon === 0
    ? <>서둘러 쓸 화장품이<br />없어요. 좋아요!</>
    : <>사용기한이 곧 끝나는<br />화장품이 <b>{soon}개</b> 있어요!</>;

  return (
    <button type="button" className={glass("card", "clear", "hm-hero")} onClick={() => setStep((step + 1) % (TIPS.length + 1))} aria-label="나화몬 이야기 더 보기">
      <span className={glass("pill", "custard", "hm-tap")}>{step === 0 ? "눌러 보세요" : "또 눌러 보세요"}</span>
      <GlassMon mood={step === 0 ? (soon > 0 ? "hi" : "happy") : "plain"} size={92} className="bob" />
      <span className="hm-say">
        {step === 0 ? first : TIPS[step - 1]}
        {step > 0 && <Dots step={step} />}
      </span>
    </button>
  );
}

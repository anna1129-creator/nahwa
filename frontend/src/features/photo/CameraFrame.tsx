import { GlassMon } from "../../components/mascot/GlassMon";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";
import "./photo.css";

const TIPS: [string, string, string][] = [
  ["pao_12", "이 그림이", "보이게"],
  ["f_drop", "글자가", "또렷하게"],
  ["f_puff", "밝은", "곳에서"],
];

export function CameraFrame() {
  return (
    <>
      <label className={glass("card", "clear", "vf")} htmlFor="cam">
        <s className="c1" /><s className="c2" /><s className="c3" /><s className="c4" />
        <GlassMon mood="hi" size={112} className="bob" />
        <span className="ask">상자가 네모 안에<br />들어오게 찍어 주세요</span>
        <span className="wait">읽고 있어요...<br />잠시만 기다려 주세요</span>
      </label>
      <div className="tips">
        {TIPS.map(([icon, a, b]) => (
          <div key={icon} className={glass("tile", "clear", "tip")}><Icon name={icon} size={38} /><span>{a}<br />{b}</span></div>
        ))}
      </div>
    </>
  );
}

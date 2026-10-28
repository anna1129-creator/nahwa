import { Link } from "react-router-dom";
import { GlassMon } from "../../components/mascot/GlassMon";
import { glass } from "../../lib/glass";

interface EmptyShelfProps {
  guest: boolean;
  onSamples: () => void;
}

export function EmptyShelf({ guest, onSamples }: EmptyShelfProps) {
  return (
    <>
      <div className={glass("card", "clear", "es")}>
        <div className="es-hole">여기에<br />첫 꽃이 피어요</div>
        <GlassMon mood="hi" size={104} className="es-mon bob" />
      </div>
      <div className="lead">
        화장품을 <b>뜯은 날</b>을 적으면 꽃이 피고,<br />사용기간이 끝나 가면 꽃이 시들어요.<br />시들기 전에 알려 드릴게요.
      </div>
      <Link className={glass("pill", "apricot", "save")} to="/photo">첫 꽃 심기 (화장품 등록)</Link>
      {guest && <button type="button" className={glass("pill", "clear", "save")} onClick={onSamples}>예시 화장품 넣어 보기</button>}
    </>
  );
}

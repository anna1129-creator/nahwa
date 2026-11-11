import { Link } from "react-router-dom";
import { GlassMon } from "../mascot/GlassMon";

const FLOAT_MS = 3200;

// 아래 오른쪽에 둥실 떠 있는 유리 나화몬. 누르면 나화몬에게 말하기로 들어간다
// 화면을 옮겨도 같은 박자로 계속 떠 있게, 지금 시각으로 애니메이션 위치를 맞춘다
export function MonButton() {
  const beat = { animationDelay: `-${Date.now() % FLOAT_MS}ms` };
  return (
    <Link className="fab fab-mon" to="/chat" aria-label="나화몬에게 말하기">
      <span className="fab-mon-ground" style={beat} />
      <span className="fab-mon-float" style={beat}><GlassMon size={62} mood="hi" /></span>
    </Link>
  );
}

import { Link } from "react-router-dom";
import { Icon } from "../../components/Icon";
import { GlassMon } from "../../components/mascot/GlassMon";
import { glass } from "../../lib/glass";

export function HomeButtons() {
  return (
    <div className="hm-acts">
      <Link className={glass("pill", "apricot", "hm-main")} to="/photo"><Icon name="ic_cam" size={24} />화장품 등록</Link>
      <Link className={glass("pill", "butter", "hm-main hm-talk")} to="/chat"><GlassMon size={30} mood="hi" />나화몬에게 말하기</Link>      <Link className={glass("tile", "clear", "hm-tile")} to="/list"><Icon name="ic_mirror" size={32} />내 화장대</Link>
      <Link className={glass("tile", "butter", "hm-tile")} to="/alarm"><Icon name="ic_bell" size={32} />알림</Link>
      <Link className={glass("tile", "vanilla", "hm-tile")} to="/room"><GlassMon size={40} />나화몬 방</Link>
    </div>
  );
}

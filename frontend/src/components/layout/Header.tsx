import { Link } from "react-router-dom";
import { glass } from "../../lib/glass";
import { Icon } from "../Icon";

interface HeaderProps {
  seeds: number | null;
  onMenu: () => void;
}

export function Logo({ to = "/" }: { to?: string }) {
  return (
    <Link className="logo" to={to}>
      <span className="en">nahwa</span>
      <span className="ko">나화</span>
    </Link>
  );
}

export function Header({ seeds, onMenu }: HeaderProps) {
  return (
    <header className="top">
      <Logo />
      <div className="top-r">
        {seeds !== null && (
          <Link className={glass("pill", "clear", "seed-pill")} to="/garden" aria-label={`씨앗 ${seeds}개 · 나화몬 정원`}>
            <Icon name="flower" size={20} /><b>{seeds}</b>
          </Link>
        )}
        <button type="button" className={glass("circle", "clear", "menu-btn")} onClick={onMenu} aria-label="메뉴">
          <Icon name="ic_more" size={22} />
        </button>
      </div>
    </header>
  );
}

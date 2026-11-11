import { useRef, useState, type MouseEvent, type PointerEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { glass } from "../../lib/glass";
import { Icon } from "../Icon";
import { MonButton } from "./MonButton";

export type TabCenter = "mon" | "camera";

interface TabBarProps {
  center: TabCenter;
  onMore: () => void;
}

interface Tab {
  to: string | null;
  icon: string;
  label: string;
}

interface Lens {
  x: number;
  drag: boolean;
  width: number;
  height: number;
}

const TABS: Tab[] = [
  { to: "/fortune", icon: "ic_cookie", label: "포춘쿠키" },
  { to: "/list", icon: "ic_mirror", label: "화장대" },
  { to: "/garden", icon: "ic_garden", label: "정원" },
  { to: null, icon: "ic_more", label: "더보기" },
];

const HOME_TAB: Tab = { to: "/", icon: "ic_home", label: "홈" };

// 홈에서는 화장대, 다른 화면에서는 같은 자리에 홈
export function tabsFor(pathname: string): Tab[] {
  return pathname === "/" ? TABS : TABS.map((tab) => (tab.to === "/list" ? HOME_TAB : tab));
}

function isOn(tab: Tab, pathname: string) {
  if (tab.to === null) {
    return false;
  }
  return tab.to === "/" ? pathname === "/" : pathname.startsWith(tab.to);
}

const LENS_W = 84;
const LENS_H = 80;
const ZOOM = 1.3;
const SETTLE_MS = 260;

function Center({ center }: { center: TabCenter }) {
  if (center === "camera") {
    return <label className={glass("circle", "custard", "fab")} htmlFor="cam" aria-label="사진 찍기"><Icon name="ic_cam" size={32} /></label>;
  }
  return <MonButton />;
}

function TabFace({ tab }: { tab: Tab }) {
  return <><Icon name={tab.icon} size={28} />{tab.label}</>;
}

// 누르고 있으면 나오는 물방울 렌즈: 렌즈 안에 탭 줄을 크게 한 벌 더 그려 돋보기처럼 보이게 한다
function Magnifier({ lens, pathname }: { lens: Lens; pathname: string }) {
  const left = lens.x - LENS_W / 2;
  const top = lens.height / 2 - LENS_H / 2;
  return (
    <span className={lens.drag ? "lens drag" : "lens"} style={{ left, top, width: LENS_W, height: LENS_H }} aria-hidden="true">
      <span
        className="lens-in"
        style={{ left: -left, top: -top, width: lens.width, height: lens.height, transformOrigin: `${lens.x}px ${lens.height / 2}px`, transform: `scale(${ZOOM})` }}
      >
        {tabsFor(pathname).map((tab) => (
          <span key={tab.label} className={isOn(tab, pathname) ? "tab on" : "tab"}><TabFace tab={tab} /></span>
        ))}
      </span>
    </span>
  );
}

export function TabBar({ center, onMore }: TabBarProps) {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const bar = useRef<HTMLDivElement>(null);
  const handled = useRef(false);
  const [lens, setLens] = useState<Lens | null>(null);

  const items = () => Array.from(bar.current?.querySelectorAll<HTMLElement>(":scope > .tab") ?? []);
  const middleOf = (el: HTMLElement) => el.offsetLeft + el.offsetWidth / 2;
  const nearest = (x: number) => {
    const all = items();
    let best = 0;
    all.forEach((el, i) => {
      if (Math.abs(middleOf(el) - x) < Math.abs(middleOf(all[best]) - x)) {
        best = i;
      }
    });
    return best;
  };
  const localX = (event: PointerEvent) => event.clientX - (bar.current?.getBoundingClientRect().left ?? 0);
  const size = () => ({ width: bar.current?.offsetWidth ?? 0, height: bar.current?.offsetHeight ?? 0 });

  const tabs = tabsFor(pathname);

  const go = (index: number) => {
    const tab = tabs[index];
    if (tab.to) {
      navigate(tab.to);
    } else {
      onMore();
    }
  };

  const down = (event: PointerEvent<HTMLDivElement>) => {
    if (event.button !== 0) {
      return;
    }
    handled.current = false;
    event.currentTarget.setPointerCapture(event.pointerId);
    setLens({ x: middleOf(items()[nearest(localX(event))]), drag: false, ...size() });
  };
  const move = (event: PointerEvent<HTMLDivElement>) => {
    if (lens) {
      const x = Math.min(Math.max(localX(event), LENS_W / 2 - 6), lens.width - LENS_W / 2 + 6);
      setLens({ ...lens, x, drag: true });
    }
  };
  const up = (event: PointerEvent<HTMLDivElement>) => {
    if (!lens) {
      return;
    }
    const index = nearest(localX(event));
    setLens({ ...lens, x: middleOf(items()[index]), drag: false });
    handled.current = true;
    window.setTimeout(() => {
      handled.current = false;
    }, 500);
    window.setTimeout(() => {
      setLens(null);
      go(index);
    }, SETTLE_MS);
  };
  const stopClick = (event: MouseEvent) => {
    if (handled.current) {
      event.preventDefault();
      handled.current = false;
    }
  };

  return (
    <nav className="tabs">
      <div
        className={glass("pill", "clear", "tabs-bar")}
        ref={bar}
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={up}
        onPointerCancel={() => setLens(null)}
        onClickCapture={stopClick}
        onContextMenu={(event) => event.preventDefault()}
      >
        {tabs.map((tab) => {
          const on = isOn(tab, pathname);
          return tab.to
            ? <Link key={tab.label} className={on ? "tab on" : "tab"} to={tab.to} draggable={false}><TabFace tab={tab} /></Link>
            : <button key={tab.label} type="button" className="tab" onClick={onMore}><TabFace tab={tab} /></button>;
        })}
        {lens && <Magnifier lens={lens} pathname={pathname} />}
      </div>
      <Center center={center} />
    </nav>
  );
}

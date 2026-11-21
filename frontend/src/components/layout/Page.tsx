import { useEffect, useRef, useState, type ReactNode } from "react";
import { useMe } from "../../app/MeContext";
import { useBodyClass } from "../../hooks/useBodyClass";
import { glass } from "../../lib/glass";
import { loadGlyphs } from "../../lib/glyphs";
import { wantBgm } from "../../lib/sound";
import { Header } from "./Header";
import { SideMenu } from "./SideMenu";
import { TabBar, type TabCenter } from "./TabBar";
import "./layout.css";

interface PageProps {
  title?: string;
  tab?: TabCenter | "none";
  sun?: boolean;
  bare?: boolean;
  bodyClass?: string;
  children: ReactNode;
}

export function Page({ title = "", tab = "mon", sun = false, bare = false, bodyClass = "", children }: PageProps) {
  const { me } = useMe();
  const [menuOpen, setMenuOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useBodyClass(bodyClass);

  useEffect(() => {
    wantBgm(bodyClass.split(" ").includes("bgm"));
  }, [bodyClass]);

  useEffect(() => {
    const caps = Array.from(box.current?.querySelectorAll<HTMLElement>("[data-cap]") ?? [], (el) => el.dataset.cap).join("");
    loadGlyphs((box.current?.textContent ?? "") + caps);
  });

  if (bare) {
    return <div ref={box}>{children}</div>;
  }
  return (
    <div ref={box}>
      <Header seeds={sun && me ? me.seeds : null} onMenu={() => setMenuOpen(true)} />
      <SideMenu open={menuOpen} onClose={() => setMenuOpen(false)} />
      {me?.guest && <div className={glass("pill", "custard", "guest-bar")}>둘러보기 중이에요. 기록은 7일 뒤에 사라져요</div>}
      {title !== "" && <h1>{title}</h1>}
      {children}
      {tab !== "none" && <TabBar center={tab} onMore={() => setMenuOpen(true)} />}
    </div>
  );
}

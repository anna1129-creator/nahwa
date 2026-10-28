import { useRef, type MouseEvent, type ReactNode } from "react";
import { glass } from "../../lib/glass";
import { sfx } from "../../lib/sound";
import "./story.css";

export function Toon({ children }: { children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const current = useRef(0);

  const cuts = () => Array.from(box.current?.querySelectorAll<HTMLElement>(".cut") ?? []);
  const step = (all: HTMLElement[]) => all[1].offsetLeft - all[0].offsetLeft;

  const onClick = (event: MouseEvent<HTMLDivElement>) => {
    const target = event.target as Element;
    const all = cuts();
    if (target.closest("a, button") || all.length < 2 || !box.current) {
      return;
    }
    const tapped = target.closest<HTMLElement>(".cut");
    if (!tapped) {
      return;
    }
    const now = Math.round(box.current.scrollLeft / step(all));
    let goal = all.indexOf(tapped);
    if (goal === now) {
      const rect = tapped.getBoundingClientRect();
      goal = now + (event.clientX < rect.left + rect.width * 0.3 ? -1 : 1);
    }
    all[goal]?.scrollIntoView({ behavior: "smooth", inline: "center", block: "nearest" });
  };

  const onScroll = () => {
    const all = cuts();
    if (all.length < 2 || !box.current) {
      return;
    }
    const index = Math.round(box.current.scrollLeft / step(all));
    if (index !== current.current) {
      current.current = index;
      sfx("page");
    }
  };

  return <div className="toon" ref={box} onClick={onClick} onScroll={onScroll}>{children}</div>;
}

interface CutProps {
  n: number;
  total: number;
  next?: boolean;
  children: ReactNode;
}

export function Cut({ n, total, next = true, children }: CutProps) {
  return (
    <section className={glass("card", "clear", "cut")} id={`cut${n}`}>
      <span className={glass("pill", "custard", "no")}>{n} / {total}</span>
      {next && <a className="nx" href={`#cut${n + 1}`}>넘기기 ›</a>}
      {children}
    </section>
  );
}

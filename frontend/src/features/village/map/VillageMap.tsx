import { useEffect, useLayoutEffect, useRef, type ReactNode } from "react";
import type { Village } from "../../../api/types";
import { FIELD, HOME, SCENERY, START, WORLD } from "../layout";
import { DecorSpots } from "./DecorSpots";
import { Ground } from "./Ground";
import "./map.css";

interface VillageMapProps {
  village: Village;
  onHome: () => void;
  onSpot: (spot: number) => void;
  children: ReactNode;
  overlay: ReactNode;
}

const DRAG_FROM = 6;     // 이만큼 움직여야 미는 것으로 본다 (그보다 작으면 누른 것)
const FRICTION = 0.92;   // 손을 뗀 뒤 미끄러짐이 줄어드는 비율 (한 장면마다)

// 마을 지도: 손가락(마우스)으로 밀어 보고, 손을 떼면 조금 더 미끄러진다
export function VillageMap({ village, onHome, onSpot, children, overlay }: VillageMapProps) {
  const view = useRef<HTMLDivElement>(null);
  const world = useRef<HTMLDivElement>(null);
  const pos = useRef<{ x: number; y: number } | null>(null);
  const drag = useRef<{ id: number; sx: number; sy: number; ox: number; oy: number; moved: boolean; vx: number; vy: number; t: number } | null>(null);
  const justDragged = useRef(false);
  const glide = useRef(0);

  const clamp = (x: number, y: number) => {
    const box = view.current;
    const w = box?.clientWidth ?? WORLD.w;
    const h = box?.clientHeight ?? WORLD.h;
    return {
      x: Math.min(0, Math.max(w - WORLD.w, x)),
      y: Math.min(0, Math.max(h - WORLD.h, y)),
    };
  };

  const put = (x: number, y: number) => {
    pos.current = clamp(x, y);
    if (world.current) {
      world.current.style.transform = `translate3d(${pos.current.x}px, ${pos.current.y}px, 0)`;
    }
  };

  useLayoutEffect(() => {
    const box = view.current;
    if (!box) {
      return;
    }
    if (pos.current === null) {
      put(Math.max(8, (box.clientWidth - START.dock - FIELD.w) / 2) - FIELD.x, 0);
    } else {
      put(pos.current.x, pos.current.y);
    }
    const again = () => pos.current && put(pos.current.x, pos.current.y);
    window.addEventListener("resize", again);
    return () => window.removeEventListener("resize", again);
  }, []);

  useEffect(() => {
    const box = view.current;
    if (!box) {
      return;
    }
    // 마우스 휠 · 터치패드로도 민다 (PC 에서 볼 때)
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      if (pos.current) {
        put(pos.current.x - e.deltaX, pos.current.y - e.deltaY);
      }
    };
    box.addEventListener("wheel", wheel, { passive: false });
    return () => box.removeEventListener("wheel", wheel);
  }, []);

  useEffect(() => () => cancelAnimationFrame(glide.current), []);

  const down = (e: React.PointerEvent) => {
    if (e.button !== 0 || !pos.current) {
      return;
    }
    cancelAnimationFrame(glide.current);
    drag.current = { id: e.pointerId, sx: e.clientX, sy: e.clientY, ox: pos.current.x, oy: pos.current.y, moved: false, vx: 0, vy: 0, t: performance.now() };
  };

  const move = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d || d.id !== e.pointerId) {
      return;
    }
    const dx = e.clientX - d.sx;
    const dy = e.clientY - d.sy;
    if (!d.moved && Math.hypot(dx, dy) < DRAG_FROM) {
      return;
    }
    if (!d.moved) {
      d.moved = true;
      view.current?.setPointerCapture(e.pointerId);
      view.current?.classList.add("dragging");
    }
    const now = performance.now();
    const before = pos.current ?? { x: 0, y: 0 };
    put(d.ox + dx, d.oy + dy);
    const dt = Math.max(1, now - d.t);
    d.vx = ((pos.current!.x - before.x) / dt) * 16;
    d.vy = ((pos.current!.y - before.y) / dt) * 16;
    d.t = now;
  };

  const up = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d || d.id !== e.pointerId) {
      return;
    }
    drag.current = null;
    view.current?.classList.remove("dragging");
    if (!d.moved) {
      return;
    }
    justDragged.current = true;
    window.setTimeout(() => { justDragged.current = false; }, 0);
    let { vx, vy } = d;
    const step = () => {
      vx *= FRICTION;
      vy *= FRICTION;
      if (Math.abs(vx) < 0.3 && Math.abs(vy) < 0.3) {
        return;
      }
      if (pos.current) {
        put(pos.current.x + vx, pos.current.y + vy);
      }
      glide.current = requestAnimationFrame(step);
    };
    glide.current = requestAnimationFrame(step);
  };

  return (
    <div
      ref={view}
      className="vm"
      onPointerDown={down}
      onPointerMove={move}
      onPointerUp={up}
      onPointerCancel={up}
      onClickCapture={(e) => {
        if (justDragged.current) {
          e.stopPropagation();
          e.preventDefault();
        }
      }}
    >
      <div ref={world} className="vm-world" style={{ width: WORLD.w, height: WORLD.h }}>
        <Ground />
        {SCENERY.map((s, i) => (
          <img key={i} className="vm-scene" src={`/static/img/${s.art}.svg`} style={{ left: s.x, top: s.y, zIndex: s.y + 60 }} alt="" draggable={false} />
        ))}
        <button type="button" className="vb vb-home" style={{ left: HOME.x, top: HOME.y, width: HOME.w, height: HOME.h, zIndex: HOME.y + HOME.h }} onClick={onHome} aria-label="나화몬 집">
          <img className="vb-art" src="/static/img/v_home.svg" width={HOME.w} height={HOME.h} alt="" draggable={false} />
        </button>
        <DecorSpots village={village} onSpot={onSpot} />
        {children}
      </div>
      {overlay}
    </div>
  );
}

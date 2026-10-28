import { useEffect, useRef, useState } from "react";
import type { PickedFlower } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface BouquetSheetProps {
  picked: number;
  picks: PickedFlower[];
  older: number;
  onClose: () => void;
}

interface Slide {
  icon: string;
  cap: string;
  rare: string;
}

const STEP = 74;

export function BouquetSheet({ picked, picks, older, onClose }: BouquetSheetProps) {
  const slides: Slide[] = picks.map((p) => ({ icon: `g_${p.kind}`, cap: `${p.name} · ${p.month}월 ${p.day}일`, rare: p.rare }));
  if (older > 0) {
    slides.push({ icon: "g_bucket", cap: `기록하기 전에 딴 꽃 ${older}송이`, rare: "" });
  }
  const wheel = useRef<HTMLDivElement>(null);
  const [cap, setCap] = useState(slides[0]?.cap ?? "");
  const waiting = useRef(false);

  const mark = () => {
    waiting.current = false;
    const box = wheel.current;
    if (!box) {
      return;
    }
    const rect = box.getBoundingClientRect();
    const middle = rect.left + rect.width / 2;
    let best = -1;
    let far = Infinity;
    Array.from(box.children).forEach((child, i) => {
      const item = child as HTMLElement;
      const b = item.getBoundingClientRect();
      const d = b.left + b.width / 2 - middle;
      if (Math.abs(d) < far) {
        far = Math.abs(d);
        best = i;
      }
      const r = d / STEP;
      const a = Math.min(Math.abs(r), 3);
      item.style.transform = `translateY(${Math.min(a * a * 3, 14)}px) rotate(${r * 14}deg) scale(${1.2 - a * 0.22})`;
      item.style.opacity = String(Math.max(0.25, 1 - a * 0.38));
    });
    if (best >= 0) {
      setCap(slides[best].cap);
    }
  };

  useEffect(() => {
    if (wheel.current) {
      wheel.current.scrollLeft = 0;
    }
    mark();
  }, []);

  const onScroll = () => {
    if (!waiting.current) {
      waiting.current = true;
      requestAnimationFrame(mark);
    }
  };

  const close = (event: { preventDefault: () => void }) => {
    event.preventDefault();
    onClose();
  };

  return (
    <div>
      <div className="g-dim" onClick={close} />
      <div className={glass("card", "clear", "g-sheet")}>
        <i className="g-grab" />
        <div className="bq-count">{picked}송이</div>
        {slides.length === 0 ? (
          <p className="bq-none">아직 딴 꽃이 없어요.<br />꽃이 활짝 피면 뽑아서 여기에 모아요.</p>
        ) : (
          <>
            <div className="bq-wheel" ref={wheel} onScroll={onScroll}>
              {slides.map((s, i) => <div key={i} className={s.rare ? `bq-item rare-${s.rare}` : "bq-item"} data-cap={s.cap}><Icon name={s.icon} size={56} /></div>)}
            </div>
            <div className="bq-cap">{cap}</div>
          </>
        )}
        <p className="small ctr"><a href="#" onClick={close}>닫기</a></p>
      </div>
    </div>
  );
}

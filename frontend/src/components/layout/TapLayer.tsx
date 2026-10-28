import { useEffect } from "react";

const PRESSABLE = "a.glass, button.glass, label.glass";
const GLOW_MS = 520;

// 유리 단추를 누르면 손끝 자리에서 빛이 번진다 (빛은 glass.css 의 .is-press)
export function TapLayer() {
  useEffect(() => {
    const onDown = (event: PointerEvent) => {
      const target = (event.target as Element | null)?.closest<HTMLElement>(PRESSABLE);
      if (!target) {
        return;
      }
      const rect = target.getBoundingClientRect();
      target.style.setProperty("--px", `${event.clientX - rect.left}px`);
      target.style.setProperty("--py", `${event.clientY - rect.top}px`);
      target.classList.remove("is-press");
      void target.offsetWidth;
      target.classList.add("is-press");
      window.setTimeout(() => target.classList.remove("is-press"), GLOW_MS);
    };
    document.addEventListener("pointerdown", onDown);
    return () => document.removeEventListener("pointerdown", onDown);
  }, []);

  return null;
}

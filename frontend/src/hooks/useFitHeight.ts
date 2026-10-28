import { useLayoutEffect, useState, type RefObject } from "react";

// 요소의 위쪽부터 화면 끝까지의 높이. 창 크기가 바뀌면 다시 잰다 (ready 가 바뀔 때도)
export function useFitHeight(ref: RefObject<HTMLElement | null>, ready: boolean, min = 380, gap = 10): number {
  const [height, setHeight] = useState(560);
  useLayoutEffect(() => {
    const fit = () => {
      const top = ref.current ? ref.current.getBoundingClientRect().top + window.scrollY : 120;
      setHeight(Math.max(min, window.innerHeight - top - gap));
    };
    fit();
    window.addEventListener("resize", fit);
    return () => window.removeEventListener("resize", fit);
  }, [ready]);
  return height;
}

import { useEffect } from "react";

export function useBodyClass(className: string): void {
  useEffect(() => {
    document.body.className = className;
    return () => {
      document.body.className = "";
    };
  }, [className]);
}

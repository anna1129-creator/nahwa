import type { ReactNode } from "react";
import { glass } from "../lib/glass";
import { GlassMon, type Mood } from "./mascot/GlassMon";

interface NoteProps {
  mood?: Mood;
  size?: number;
  children: ReactNode;
}

export function Note({ mood = "hi", size = 76, children }: NoteProps) {
  return (
    <div className={glass("card", "clear", "note")}>
      <div className="row">
        <GlassMon mood={mood} size={size} />
        <div className="grow say">{children}</div>
      </div>
    </div>
  );
}

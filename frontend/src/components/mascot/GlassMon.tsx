import type { CSSProperties } from "react";
import "./gmon.css";

export type Mood = "plain" | "hi" | "happy" | "love" | "sweat";
export type Who = "nahwa" | "nawa" | "ninan" | "nana" | "jjon" | "kkul";

interface GlassMonProps {
  who?: Who;
  mood?: Mood;
  size?: number;
  flat?: boolean;
  className?: string;
}

function Eyes({ who, mood }: { who: Who; mood: Mood }) {
  if (who === "nawa") {
    return (
      <g stroke="#fff" strokeLinecap="round" fill="none">
        <path d="M59 136h16M125 136h16" strokeWidth="3.6" />
        <path d="M61 139q6 4 12 0M127 139q6 4 12 0" strokeWidth="2.4" />
      </g>
    );
  }
  if (mood === "happy") {
    return (
      <g fill="none" stroke="#3A3226" strokeWidth="4" strokeLinecap="round">
        <path d="M59 139q8-10 16 0" />
        <path d="M125 139q8-10 16 0" />
      </g>
    );
  }
  if (mood === "love") {
    return (
      <g fill="#FF8C9E">
        <path d="M67 144c-9-6-12-11-9-15c3-3 7-2 9 1c2-3 6-4 9-1c3 4 0 9-9 15z" />
        <path d="M133 144c-9-6-12-11-9-15c3-3 7-2 9 1c2-3 6-4 9-1c3 4 0 9-9 15z" />
      </g>
    );
  }
  return (
    <g>
      <circle cx="67" cy="136" r="5.8" fill="#3A3226" />
      <circle cx="69" cy="134" r="1.8" fill="#fff" />
      <circle cx="133" cy="136" r="5.8" fill="#3A3226" />
      <circle cx="135" cy="134" r="1.8" fill="#fff" />
    </g>
  );
}

function Crown({ who }: { who: Who }) {
  if (who === "ninan") {
    return (
      <g fill="rgba(255, 255, 255, .96)" stroke="#BFE3F2" strokeWidth="2.4">
        <circle cx="84" cy="58" r="11" />
        <circle cx="100" cy="50" r="14" />
        <circle cx="117" cy="58" r="10" />
      </g>
    );
  }
  if (who === "nana") {
    return (
      <g transform="rotate(14 140 66)" fill="#FF9FB2" stroke="#fff" strokeWidth="2.4" strokeLinejoin="round">
        <path d="M140 66l-20-12v24zM140 66l20-12v24z" />
        <circle cx="140" cy="66" r="6" />
      </g>
    );
  }
  if (who === "jjon") {
    return (
      <g fill="none" stroke="#fff" strokeLinecap="round">
        <path d="M100 66c0-12 4-22 14-22c8 0 10 10 3 12c-5 1-7-4-4-6" strokeWidth="3.4" />
        <ellipse cx="88" cy="52" rx="11" ry="6" fill="rgba(191, 216, 160, .95)" strokeWidth="2.4" transform="rotate(-30 88 52)" />
      </g>
    );
  }
  if (who === "kkul") {
    return (
      <path d="M140 46l5.6 11.4 12.6 1.8-9.1 8.9 2.2 12.5-11.3-5.9-11.3 5.9 2.2-12.5-9.1-8.9 12.6-1.8z"
        fill="#FFF3B0" stroke="#fff" strokeWidth="2.4" strokeLinejoin="round" />
    );
  }
  if (who === "nawa") {
    return (
      <g>
        <path d="M100 68V46" stroke="#fff" strokeWidth="3" strokeLinecap="round" />
        <ellipse cx="88" cy="44" rx="13" ry="7" fill="rgba(191, 216, 160, .95)" stroke="#fff" strokeWidth="2.4" transform="rotate(-25 88 44)" />
        <ellipse cx="112" cy="42" rx="13" ry="7" fill="rgba(191, 216, 160, .95)" stroke="#fff" strokeWidth="2.4" transform="rotate(25 112 42)" />
      </g>
    );
  }
  return (
    <g transform="rotate(-12 140 68)">
      <g fill="rgba(255, 237, 168, .92)" stroke="#fff" strokeWidth="2.4">
        <circle cx="140" cy="54.2" r="9.5" />
        <circle cx="153.1" cy="63.7" r="9.5" />
        <circle cx="148.1" cy="79.1" r="9.5" />
        <circle cx="131.9" cy="79.1" r="9.5" />
        <circle cx="126.9" cy="63.7" r="9.5" />
      </g>
      <circle cx="140" cy="68" r="7.4" fill="#F7C65A" stroke="#fff" strokeWidth="2.4" />
    </g>
  );
}

export function GlassMon({ who = "nahwa", mood = "plain", size = 100, flat = false, className = "" }: GlassMonProps) {
  const style = { "--s": `${size}px` } as CSSProperties;
  const ink = who === "nawa" ? "#fff" : "#3A3226";
  return (
    <span className={`gmon w-${who} m-${mood}${flat ? " flat" : ""} ${className}`} style={style} aria-hidden="true">
      <span className="gmon-shadow" />
      <span className="gmon-arm l" />
      <span className="gmon-body" />
      <span className="gmon-arm r" />
      <svg className="gmon-face" viewBox="0 0 200 200">
        <Crown who={who} />
        <ellipse className="gmon-cheek" cx="50" cy="150" rx="13" ry="8" />
        <ellipse className="gmon-cheek" cx="150" cy="150" rx="13" ry="8" />
        <Eyes who={who} mood={mood} />
        <path d="M91 145q4.5 7 9 0q4.5 7 9 0" fill="none" stroke={ink} strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round" />
        {mood === "hi" && <path d="M192 92q6 4 6 11M185 86q9 3 12 10" fill="none" stroke="rgba(139, 94, 52, .55)" strokeWidth="2.4" strokeLinecap="round" />}
        {mood === "sweat" && <path d="M48 96q-8 11 0 15q8-4 0-15z" fill="rgba(214, 236, 245, .95)" stroke="#fff" strokeWidth="2" />}
      </svg>
    </span>
  );
}

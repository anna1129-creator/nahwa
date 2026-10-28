import { useState } from "react";
import { readSession, writeSession } from "../../lib/safeStorage";

const KINDS = ["honey", "apricot", "cream"] as const;
type Kind = (typeof KINDS)[number];
const KEY = "nahwa-bg";

function pickKind(): Kind {
  const asked = new URLSearchParams(window.location.search).get("bg");
  if (asked && (KINDS as readonly string[]).includes(asked)) {
    writeSession(KEY, asked);
  }
  const kept = readSession(KEY);
  return kept && (KINDS as readonly string[]).includes(kept) ? (kept as Kind) : "honey";
}

export function Backdrop() {
  const [kind] = useState(pickKind);
  return (
    <div className="backdrop" data-bg={kind} aria-hidden="true">
      <i className="b1" /><i className="b2" /><i className="b3" /><i className="b4" /><i className="b5" /><i className="b6" />
    </div>
  );
}

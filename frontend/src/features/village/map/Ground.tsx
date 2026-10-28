import { memo } from "react";
import { CELL, EDGES, FIELD, FIELD_PAD, HOME, NODES, SPOTS, WORLD, type Box } from "../layout";

// 풀밭 위 작은 풀 · 꽃 자리: 늘 같은 자리에 나오도록 정해진 수열로 뿌린다
function scatter(count: number, seed: number): { x: number; y: number; k: number }[] {
  const boxes: Box[] = [HOME, FIELD, ...Object.values(SPOTS)];
  const found: { x: number; y: number; k: number }[] = [];
  let n = seed;
  const next = () => {
    n = (n * 1103515245 + 12345) % 2147483648;
    return n / 2147483648;
  };
  while (found.length < count) {
    const x = 20 + next() * (WORLD.w - 40);
    const y = 20 + next() * (WORLD.h - 40);
    const inside = boxes.some((b) => x > b.x - 8 && x < b.x + b.w + 8 && y > b.y - 8 && y < b.y + b.h + 8);
    if (!inside) {
      found.push({ x, y, k: Math.floor(next() * 4) });
    }
  }
  return found;
}

const TUFTS = scatter(70, 7);
const BLOOMS = ["#FFD3DC", "#FFFFFF", "#FFEDA8", "#D6ECF5"];

function Path() {
  const lines = EDGES.map(([a, b]) => `M${NODES[a].x} ${NODES[a].y}L${NODES[b].x} ${NODES[b].y}`).join("");
  return (
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d={lines} stroke="#EEDCB0" strokeWidth="30" />
      <path d={lines} stroke="#FFF8E6" strokeWidth="24" />
      <path d={lines} stroke="#fff" strokeWidth="2" strokeDasharray="1 16" opacity=".9" />
    </g>
  );
}

function Field() {
  const rows = [1, 2, 3].map((r) => FIELD.y + FIELD_PAD.y + CELL.h * r);
  return (
    <g>
      <rect x={FIELD.x} y={FIELD.y} width={FIELD.w} height={FIELD.h} rx="30" fill="#F2DDBA" stroke="#E2C394" strokeWidth="2" />
      <rect x={FIELD.x + 8} y={FIELD.y + 8} width={FIELD.w - 16} height={FIELD.h - 16} rx="24" fill="none" stroke="#fff" strokeWidth="1.5" opacity=".6" />
      {rows.map((y) => <path key={y} d={`M${FIELD.x + 18} ${y}H${FIELD.x + FIELD.w - 18}`} stroke="#E2C394" strokeWidth="1.5" strokeDasharray="4 6" />)}
    </g>
  );
}

function GroundArt() {
  return (
    <svg className="vm-ground" viewBox={`0 0 ${WORLD.w} ${WORLD.h}`} width={WORLD.w} height={WORLD.h} aria-hidden="true">
      <defs>
        <radialGradient id="vg-a"><stop offset="0" stopColor="#E2EBBE" /><stop offset="1" stopColor="#E2EBBE" stopOpacity="0" /></radialGradient>
        <radialGradient id="vg-b"><stop offset="0" stopColor="#FFF6D6" /><stop offset="1" stopColor="#FFF6D6" stopOpacity="0" /></radialGradient>
      </defs>
      <rect width={WORLD.w} height={WORLD.h} fill="#EEF2D3" />
      <circle cx="110" cy="460" r="260" fill="url(#vg-a)" />
      <circle cx="620" cy="820" r="280" fill="url(#vg-a)" />
      <circle cx="360" cy="190" r="300" fill="url(#vg-b)" />
      <circle cx="360" cy="1060" r="260" fill="url(#vg-b)" />
      <Path />
      <Field />
      {TUFTS.map((t, i) =>
        t.k === 0 ? (
          <g key={i} transform={`translate(${t.x} ${t.y})`}>
            {[0, 72, 144, 216, 288].map((a) => <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 3} cy={Math.sin((a * Math.PI) / 180) * 3} r="2.4" fill={BLOOMS[i % 4]} stroke="#C9A77C" strokeWidth=".8" />)}
            <circle r="1.8" fill="#F7C65A" />
          </g>
        ) : (
          <path key={i} d={`M${t.x - 5} ${t.y}q2-7 3-9M${t.x} ${t.y}q0-8 1-11M${t.x + 5} ${t.y}q-2-6-3-8`} fill="none" stroke="#B9CC94" strokeWidth="1.6" strokeLinecap="round" />
        ),
      )}
    </svg>
  );
}

export const Ground = memo(GroundArt);

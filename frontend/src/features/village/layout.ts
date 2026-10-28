import type { BuildingKind, VillagerId } from "../../api/types";

// 마을 지도의 자리 (지도 안의 px). 지도는 화면보다 커서 손가락으로 밀어 본다
export const WORLD = { w: 720, h: 1180 };

export interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

export const HOME: Box = { x: 275, y: 96, w: 170, h: 150 };

export const SPOTS: Record<BuildingKind, Box> = {
  hive: { x: 70, y: 140, w: 100, h: 108 },
  shop: { x: 540, y: 124, w: 140, h: 122 },
  atelier: { x: 30, y: 360, w: 140, h: 128 },
  fountain: { x: 580, y: 380, w: 104, h: 100 },
  house1: { x: 40, y: 600, w: 112, h: 102 },
  house2: { x: 570, y: 600, w: 112, h: 102 },
  greenhouse: { x: 276, y: 790, w: 168, h: 126 },
  house3: { x: 90, y: 930, w: 112, h: 102 },
  house4: { x: 520, y: 930, w: 112, h: 102 },
};

export const ART: Record<BuildingKind, string> = {
  hive: "v_hive",
  shop: "v_shop",
  atelier: "v_atelier",
  fountain: "v_fountain",
  house1: "v_house_ninan",
  house2: "v_house_nana",
  house3: "v_house_jjon",
  house4: "v_house_kkul",
  greenhouse: "v_greenhouse",
};

// 밭: 세 칸씩 네 줄 (칸이 늘면 왼쪽 위부터 채운다). 폰 화면 하나에 밭이 다 들어오는 폭
export const FIELD: Box = { x: 229, y: 286, w: 262, h: 460 };
export const FIELD_COLS = 3;
export const CELL = { w: 82, h: 112 };
export const FIELD_PAD = { x: 8, y: 6 };

// 꾸미기 자리 (아래 가운데가 이 점에 닿는다)
export const DECOR_SPOTS: { x: number; y: number }[] = [
  { x: 206, y: 150 }, { x: 500, y: 150 }, { x: 60, y: 330 }, { x: 660, y: 344 }, { x: 100, y: 580 },
  { x: 632, y: 580 }, { x: 226, y: 872 }, { x: 494, y: 872 }, { x: 252, y: 1138 }, { x: 470, y: 1138 },
];

export const DECOR_ART: Record<string, string> = {
  fence: "v_d_fence", lamp: "v_d_lamp", bench: "v_d_bench", tree: "v_d_tree",
  balloon: "v_d_balloon", swing: "v_d_swing", arch: "v_d_arch", pond: "v_d_pond",
};

// 가장자리 풍경 (누를 수 없음)
export const SCENERY: { art: string; x: number; y: number }[] = [
  { art: "v_tree", x: 0, y: 26 }, { art: "v_tree", x: 640, y: 16 }, { art: "v_bush", x: 196, y: 52 }, { art: "v_bush", x: 470, y: 46 },
  { art: "v_tree", x: -16, y: 500 }, { art: "v_tree", x: 660, y: 500 }, { art: "v_bush", x: 646, y: 812 }, { art: "v_bush", x: 12, y: 808 },
  { art: "v_tree", x: 0, y: 1084 }, { art: "v_tree", x: 648, y: 1084 }, { art: "v_bush", x: 332, y: 1126 },
];

// 길: 이웃들이 걷는 점과 그 사이 길
export const NODES: Record<string, { x: number; y: number }> = {
  A: { x: 360, y: 250 }, T: { x: 360, y: 270 }, B: { x: 204, y: 270 }, C: { x: 516, y: 270 },
  G: { x: 120, y: 262 }, H: { x: 610, y: 258 }, I: { x: 204, y: 476 }, J: { x: 516, y: 476 },
  D: { x: 204, y: 764 }, E: { x: 516, y: 764 }, F: { x: 360, y: 764 }, K: { x: 110, y: 716 },
  L: { x: 640, y: 716 }, M: { x: 360, y: 930 }, P: { x: 360, y: 1000 }, N: { x: 160, y: 1046 }, O: { x: 590, y: 1046 },
};

export const EDGES: [string, string][] = [
  ["A", "T"], ["T", "B"], ["T", "C"], ["B", "G"], ["C", "H"], ["B", "I"], ["I", "D"], ["C", "J"], ["J", "E"],
  ["D", "F"], ["F", "E"], ["D", "K"], ["E", "L"], ["F", "M"], ["M", "P"], ["P", "N"], ["P", "O"],
];

// 이웃마다 처음 서 있는 곳 (집 앞)
export const HOME_NODE: Record<VillagerId, string> = {
  nahwa: "A", nawa: "T", ninan: "K", nana: "L", jjon: "N", kkul: "O",
};

// 처음 지도를 열었을 때 밭이 오른쪽 단추 줄(dock px)을 피해 보이게
export const START = { dock: 68 };

export function neighbors(node: string): string[] {
  return EDGES.flatMap(([a, b]) => (a === node ? [b] : b === node ? [a] : []));
}

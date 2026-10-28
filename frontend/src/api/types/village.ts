// 나화 마을: 건물 · 공방 · 창고 · 부탁 · 꾸미기
export type BuildingKind = "hive" | "shop" | "atelier" | "house1" | "house2" | "house3" | "house4" | "fountain" | "greenhouse";
export type BuildingState = "empty" | "building" | "upgrading" | "ready" | "done";
export type VillagerId = "nahwa" | "nawa" | "ninan" | "nana" | "jjon" | "kkul";

export interface Building {
  kind: BuildingKind;
  name: string;
  about: string;
  state: BuildingState;
  opened: boolean;
  level: number;
  max: number;
  cost: number;
  time: string;
  unlock: number;
  locked: boolean;
  left: number;
  total: number;
  who: VillagerId | null;
  next: { cost: number; time: string } | null;
  hive: { ready: number; cap: number; per: number; left: number; every: number } | null;
  job: { recipe: string; name: string; left: number; total: number } | null;
}

export interface Need {
  item: string;
  name: string;
  count: number;
  have: number;
}

export interface Recipe {
  id: string;
  name: string;
  needs: Need[];
  time: string;
  value: number;
  atelier: number;
  open: boolean;
  can: boolean;
}

export interface StoredItem {
  item: string;
  name: string;
  count: number;
  sell: number;
  kind: "flower" | "product";
}

export interface Order {
  slot: number;
  who: VillagerId | "";
  name: string;
  wants: Need[];
  honey: number;
  exp: number;
  gift: "" | "seed" | "tonic";
  ready: boolean;
  left: number;
  can: boolean;
}

export interface DecorKind {
  id: string;
  name: string;
  cost: number;
  cozy: number;
  unlock: number;
  locked: boolean;
}

export interface Village {
  honey: number;
  buildings: Building[];
  recipes: Recipe[];
  items: StoredItem[];
  orders: Order[];
  villagers: { id: VillagerId; name: string }[];
  decor: { spots: { spot: number; kind: string | null; name: string }[]; kinds: DecorKind[]; cozy: number; bonus: number; max: number };
  plots: { have: number; max: number; next: { cost: number; unlock: number; locked: boolean } | null };
  shop: { seed_price: number; seed_left: number };
  effects: { pest: number; luck: number };
}

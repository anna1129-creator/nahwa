// 정원: 밭 · 정원사 · 퀘스트 · 도감 · 일어난 일(events)
import type { BuildingKind, Village, VillagerId } from "./village";

export type PlotStage = "seed" | "water" | "sprout" | "water2" | "bud" | "bloom";

export interface Plot {
  kind: string;
  stage: PlotStage;
  left: number;
  pest: number;
}

export interface SeedKind {
  kind: string;
  name: string;
  times: string;
  points: number;
  level: number;
  locked: boolean;
}

export type Rare = "" | "shiny" | "rainbow";

export interface PickedFlower {
  kind: string;
  name: string;
  rare: Rare;
  month: number;
  day: number;
}

export interface Bundle {
  seeds?: number;
  exp?: number;
  tonics?: number;
}

export interface Quest {
  id: "water" | "plant" | "pick" | "deliver";
  label: string;
  goal: number;
  done: number;
  claimed: boolean;
  reward: Bundle;
}

export interface DexEntry {
  kind: string;
  rare: Rare;
  name: string;
  found: boolean;
}

export interface GardenRpg {
  level: number;
  title: string;
  exp: number;
  need: number;
  tonics: number;
  quests: Quest[];
  chest: { ready: boolean; claimed: boolean };
  dex: DexEntry[];
}

export type GardenEvent =
  | { type: "exp"; amount: number }
  | { type: "level"; level: number; title: string; rewards: Bundle; unlocked: string[] }
  | { type: "pest"; slot: number }
  | { type: "shoo"; slot: number }
  | { type: "drop"; item: "tonic" }
  | { type: "tonic"; slot: number }
  | { type: "pick"; points: number; kind: string; rare: Rare }
  | { type: "reward"; quest: string; reward: Bundle }
  | { type: "flower"; kind: string; count: number }
  | { type: "honey"; amount: number }
  | { type: "built"; kind: BuildingKind; name: string; spent: number }
  | { type: "upgrading"; kind: BuildingKind; name: string; level: number; spent: number }
  | { type: "opened"; kind: BuildingKind; name: string; level: number }
  | { type: "movein"; who: VillagerId; name: string }
  | { type: "rush"; kind: BuildingKind; name: string }
  | { type: "crafting"; recipe: string; name: string }
  | { type: "crafted"; recipe: string; name: string }
  | { type: "order"; who: VillagerId; name: string; honey: number; exp: number }
  | { type: "gift"; item: "seed" | "tonic" }
  | { type: "skip"; slot: number }
  | { type: "bought"; item: string; name: string; spent: number }
  | { type: "sold"; item: string; name: string; honey: number }
  | { type: "decor"; kind: string; name: string; spent: number }
  | { type: "cleared"; spot: number };

export type Reward = "coupon" | "ticket" | null;

export interface Garden {
  seeds: number;
  score: number;
  picked: number;
  gift: number;
  coupons: number;
  tickets: number;
  can_make: boolean;
  plots: (Plot | null)[];
  kinds: SeedKind[];
  picks: PickedFlower[];
  older_picks: number;
  reward: Reward;
  rpg: GardenRpg;
  village: Village;
  events: GardenEvent[];
  rules: { daily_seeds: number; coupon_every: number; pest_hp: Record<string, number> };
}


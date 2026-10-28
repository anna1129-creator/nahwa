import { request } from "../client";
import type { Garden } from "../types";

// 마을도 정원과 같이 바뀐 정원 전체를 돌려준다
export const buildPlace = (kind: string) => request<Garden>("/garden/build", { body: { kind } });
export const openPlace = (kind: string) => request<Garden>("/garden/open", { body: { kind } });
export const upgradePlace = (kind: string) => request<Garden>("/garden/upgrade", { body: { kind } });
export const rushPlace = (kind: string) => request<Garden>("/garden/rush", { body: { kind } });
export const collectHoney = () => request<Garden>("/garden/collect", { method: "POST" });
export const craftItem = (recipe: string) => request<Garden>("/garden/craft", { body: { recipe } });
export const takeCraft = () => request<Garden>("/garden/take", { method: "POST" });
export const deliverOrder = (slot: number) => request<Garden>("/garden/deliver", { body: { slot } });
export const skipOrder = (slot: number) => request<Garden>("/garden/skip", { body: { slot } });
export const buySeed = () => request<Garden>("/garden/seed", { method: "POST" });
export const sellItem = (item: string) => request<Garden>("/garden/sell", { body: { item } });
export const buyPlot = () => request<Garden>("/garden/plot", { method: "POST" });
export const placeDecor = (spot: number, kind: string | null) => request<Garden>("/garden/decor", { body: { spot, kind } });

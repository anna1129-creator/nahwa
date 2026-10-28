import { request } from "../client";
import type { Garden } from "../types";

// 정원은 무엇을 누르든 바뀐 정원 전체를 돌려준다
export const getGarden = () => request<Garden>("/garden");
export const plantSeed = (slot: number, kind: string) => request<Garden>("/garden/plant", { body: { slot, kind } });
export const waterPlot = (slot: number) => request<Garden>("/garden/water", { body: { slot } });
export const pickFlower = (slot: number) => request<Garden>("/garden/pick", { body: { slot } });
export const shooPest = (slot: number) => request<Garden>("/garden/shoo", { body: { slot } });
export const giveTonic = (slot: number) => request<Garden>("/garden/tonic", { body: { slot } });
export const claimQuest = (id: string) => request<Garden>("/garden/quest", { body: { id } });
export const makeCoupon = () => request<Garden>("/garden/coupon", { method: "POST" });
export const makeTicket = () => request<Garden>("/garden/ticket", { method: "POST" });

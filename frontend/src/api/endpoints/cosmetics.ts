import { BOX_SIDE, smallerPhoto } from "../../lib/image";
import { request } from "../client";
import type { AlarmRow, CategoryGroup, Cosmetic, CosmeticInput, Home, PhotoRead } from "../types";

export const getHome = () => request<Home>("/home");

export const getCategories = () => request<{ groups: CategoryGroup[] }>("/categories");
export const getCosmetics = () => request<{ items: Cosmetic[] }>("/cosmetics");
export const getCosmetic = (id: number) => request<Cosmetic>(`/cosmetics/${id}`);
export const addCosmetic = (input: CosmeticInput) => request<{ ok: true }>("/cosmetics", { body: input });
export const editCosmetic = (id: number, input: CosmeticInput) =>
  request<{ ok: true }>(`/cosmetics/${id}`, { method: "PUT", body: input });
export const deleteCosmetic = (id: number, reason: string) =>
  request<{ ok: true }>(`/cosmetics/${id}/delete`, { body: { reason } });

export async function readPhoto(file: File) {
  const form = new FormData();
  form.append("photo", await smallerPhoto(file, BOX_SIDE));
  return request<{ read: PhotoRead }>("/photo", { form });
}

export const getAlarms = () => request<{ coming: AlarmRow[] }>("/alarm");

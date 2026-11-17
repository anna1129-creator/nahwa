import { request } from "../client";
import type { IngredientList, Suspects } from "../types";

export const getIngredients = (id: number) => request<IngredientList>(`/cosmetics/${id}/ingredients`);

export const saveIngredients = (id: number, text: string) =>
  request<IngredientList>(`/cosmetics/${id}/ingredients`, { method: "PUT", body: { text } });

export function readIngredientPhoto(id: number, file: File) {
  const form = new FormData();
  form.append("photo", file);
  return request<IngredientList>(`/cosmetics/${id}/ingredients/photo`, { form });
}

export const getSuspects = () => request<Suspects>("/ingredients/suspects");

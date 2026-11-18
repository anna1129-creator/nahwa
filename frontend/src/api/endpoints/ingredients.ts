import { INGREDIENT_SIDE, smallerPhoto } from "../../lib/image";
import { request } from "../client";
import type { IngredientList, IngredientRead, Suspects } from "../types";

export const getIngredients = (id: number) => request<IngredientList>(`/cosmetics/${id}/ingredients`);

export const saveIngredients = (id: number, text: string) =>
  request<IngredientList>(`/cosmetics/${id}/ingredients`, { method: "PUT", body: { text } });

export async function readIngredientPhoto(id: number, file: File) {
  const form = new FormData();
  form.append("photo", await smallerPhoto(file, INGREDIENT_SIDE));
  return request<IngredientRead>(`/cosmetics/${id}/ingredients/photo`, { form });
}

export const getSuspects = () => request<Suspects>("/ingredients/suspects");

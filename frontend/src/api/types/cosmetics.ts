// 화장대: 화장품 한 개 · 등록 칸 · 종류 · 사진 읽기 · 홈 · 알림
export type Flower = "bloom" | "tilt" | "wilt" | "fallen";

export interface Cosmetic {
  id: number;
  brand: string;
  name: string;
  category: string | null;
  icon: string;
  open_date: string;
  pao_month: number;
  pao_guessed: boolean;
  left: number;
  flower: Flower;
  hot: boolean;
}

export interface CosmeticInput {
  brand: string;
  name: string;
  open_date: string;
  category: string | null;
  pao_month: number | null;
}

export interface FormValues {
  brand: string;
  name: string;
  open_date: string;
  category: string | null;
  pao_month: number | null;
  pao_guessed: boolean;
}

export interface Home {
  today: { month: number; day: number; weekday: string };
  soon: number;
  gone: number;
  count: number;
  hurry: Cosmetic | null;
}

export interface CategoryGroup {
  name: string;
  icon: string;
  smalls: string[];
}

export interface PhotoRead {
  brand: string | null;
  name: string | null;
  pao_month: number | null;
}

export interface AlarmRow {
  when: string;
  name: string;
  text: string;
}

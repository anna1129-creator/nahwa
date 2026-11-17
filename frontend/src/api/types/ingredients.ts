// 전성분: 화장품 한 개의 성분 목록 · 나에게 안 맞았던 성분
export interface IngredientList {
  names: string[];
  suspects: string[];
}

export interface IngredientRead {
  names: string[];
}

export interface SuspectItem {
  name: string;
  bad: number;
  good: number;
  gap: number;
}

export interface Suspects {
  bad_total: number;
  good_total: number;
  min_bad: number;
  items: SuspectItem[];
}

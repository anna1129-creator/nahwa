// 나화몬 방 · 심리테스트
export interface Room {
  score: number;
  tests: number;
}

export interface QuizTest {
  key: string;
  title: string;
  tag: string;
  count: number;
  cover: string[];
  last: { name: string; title: string } | null;
}

export interface QuizList {
  first: boolean;
  tickets: number;
  tests: QuizTest[];
  coupon_every: number;
}

export interface QuizQuestions {
  title: string;
  tag: string;
  tickets: number;
  questions: { ask: string; a: string; b: string }[];
}

export interface QuizResult {
  tag: string;
  name: string;
  full: string;
  one: string;
  rows: [string, string][];
  match: { name: string; title: string } | null;
}

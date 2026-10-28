// 나화 이야기(만화). 그림은 서버가 조각(StoryNode)으로 보내고 StoryPicture 가 그린다

export type StoryNode =
  | { t: "img"; src: string; w: number; cls: string }
  | { t: "actor"; src: string; w: number; say: string; mark: string; cls: string }
  | { t: "stage"; road: boolean; in: StoryNode[] }
  | { t: "col"; in: StoryNode[] }
  | { t: "mark"; text: string }
  | { t: "slip"; text: string }
  | { t: "shot"; cls: string; in: StoryNode[] }
  | { t: "screen"; title: string; in: StoryNode[] }
  | { t: "field"; label: string; value: string; cls: string }
  | { t: "wait"; text: string }
  | { t: "product"; pao: string; cls: string };

export interface Episode {
  number: number;
  key: string;
  title: string;
  cover: StoryNode[];
}

export interface Story {
  title: string;
  cuts: { says: string; picture: StoryNode }[];
  next: string | null;
}

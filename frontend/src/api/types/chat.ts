export interface ChatCard {
  kind: "insert" | "delete";
  title: string;
  lines: string[];
  token: string;
}

export interface ChatAnswer {
  reply: string;
  cards: ChatCard[];
}

export interface ChatSaid {
  role: "user" | "bot";
  text: string;
}

export interface ChatCard {
  kind: "insert" | "delete";
  title: string;
  lines: string[];
  token: string;
}

export interface ChatLink {
  to: string;
  label: string;
}

export interface ChatAnswer {
  reply: string;
  cards: ChatCard[];
  links: ChatLink[];
}

export interface ChatSaid {
  role: "user" | "bot";
  text: string;
}

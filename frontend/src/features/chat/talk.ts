import type { ChatCard, ChatLink, ChatSaid } from "../../api/types";
import { readSession, writeSession } from "../../lib/safeStorage";

export type CardState = "ask" | "sending" | "done" | "cancel" | "fail" | "undoing" | "undone";

export interface CardLine extends ChatCard {
  state: CardState;
  note: string;
  undo?: string;
}

export interface TalkLine {
  id: number;
  role: "user" | "bot";
  text: string;
  question: string;
  cards: CardLine[];
  links: ChatLink[];
  intro: boolean;
  failed: boolean;
  reported: boolean;
}

const KEY = "nahwa.chat";
const HISTORY = 10;

export const HINTS = ["곧 끝나는 거 있어?", "토너 어제 뜯었어", "지금까지 버린 거 정리해 줘", "정원 게임 할래!"];

export const INTRO: TalkLine = {
  id: 0,
  role: "bot",
  text: "안녕하세요, 나화몬이에요. 화장대에 뭐가 있는지, 언제까지 쓸 수 있는지 물어보세요. \"토너 어제 뜯었어\"처럼 말하면 등록 확인 창도 띄워 드려요.",
  question: "",
  cards: [],
  links: [],
  intro: true,
  failed: false,
  reported: false,
};

export function loadTalk(): TalkLine[] {
  try {
    const saved = JSON.parse(readSession(KEY) ?? "null");
    if (!Array.isArray(saved) || saved.length === 0) {
      return [INTRO];
    }
    return (saved as TalkLine[]).map((line) => ({
      ...line,
      links: line.links ?? [],
      cards: line.cards.map((card) => {
        if (card.state === "sending") {
          return { ...card, state: "ask" };
        }
        return card.state === "undoing" ? { ...card, state: "done" } : card;
      }),
    }));
  } catch {
    return [INTRO];
  }
}

export function saveTalk(lines: TalkLine[]): void {
  writeSession(KEY, JSON.stringify(lines.slice(-40)));
}

export function historyOf(lines: TalkLine[]): ChatSaid[] {
  return lines
    .filter((line) => !line.intro && !line.failed)
    .slice(-HISTORY)
    .map((line) => ({ role: line.role, text: line.text }));
}

export function botLine(id: number, question: string, text: string, cards: ChatCard[] = [], failed = false, links: ChatLink[] = []): TalkLine {
  return {
    id,
    role: "bot",
    text,
    question,
    cards: cards.map((card) => ({ ...card, state: "ask", note: "" })),
    links,
    intro: false,
    failed,
    reported: false,
  };
}

export function userLine(id: number, text: string): TalkLine {
  return { id, role: "user", text, question: "", cards: [], links: [], intro: false, failed: false, reported: false };
}

import { request } from "../client";
import type { ChatAnswer, ChatSaid } from "../types";

export const sendChat = (message: string, history: ChatSaid[]) =>
  request<ChatAnswer>("/chat", { body: { message, history } });
export const confirmCard = (token: string) => request<{ done: string }>("/chat/confirm", { body: { token } });
export const reportAnswer = (question: string, answer: string) =>
  request<{ ok: true }>("/chat/report", { body: { question, answer, reason: "" } });

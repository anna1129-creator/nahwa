import { request } from "../client";
import type { Episode, Fortune, QuizList, QuizQuestions, QuizResult, Room, Story } from "../types";

export const getFortune = () => request<Fortune>("/fortune");
export const openAnotherFortune = () => request<Fortune>("/fortune/more", { method: "POST" });

export const getRoom = () => request<Room>("/room");

export const getEpisodes = () => request<{ episodes: Episode[] }>("/story");
export const getStory = (key: string) => request<Story>(`/story/${key}`);

export const getQuizList = () => request<QuizList>("/quiz");
export const getQuiz = (key: string) => request<QuizQuestions>(`/quiz/${key}`);
export const finishQuiz = (key: string, answers: string) => request<{ result: string }>(`/quiz/${key}`, { body: { answers } });
export const getQuizResult = (key: string) => request<QuizResult>(`/quiz/${key}/result`);

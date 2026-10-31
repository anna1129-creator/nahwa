import { request } from "../client";
import type { AdminNumbers, Me, PrivacyInfo } from "../types";

export const getMe = () => request<Me>("/me");
export const reportAppOpen = () => request<{ ok: true }>("/app-open", { method: "POST" });
export const addSamples = () => request<{ ok: true }>("/demo/sample", { method: "POST" });
export const deleteAccount = () => request<{ ok: true }>("/account/delete", { method: "POST" });
export const getAdmin = () => request<AdminNumbers>("/admin");
export const getPrivacy = () => request<PrivacyInfo>("/privacy");

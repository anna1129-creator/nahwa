// 로그인한 사람 · 관리자 숫자 · 개인정보처리방침
export interface Me {
  guest: boolean;
  seeds: number;
  admin: boolean;
  vapid_key: string;
}

export interface AdminBar {
  name: string;
  count: number;
  percent: number;
}

export interface AdminNumbers {
  users: number;
  today_visit: number;
  month_visit: number;
  photo_total: number;
  photo_ok: number;
  rate: number;
  day_tokens: number;
  month_tokens: number;
  kinds: AdminBar[];
  reasons: AdminBar[];
  chat_reports: ChatReport[];
  agent: AgentRuns;
}

export interface AgentFailure {
  status: string;
  rounds: number;
  tools: string[];
  ms: number;
  error: string;
  created_at: string;
}

export interface AgentRuns {
  total: number;
  failed: number;
  avg_ms: number;
  avg_tokens: number;
  tools: AdminBar[];
  failures: AgentFailure[];
}

export interface ChatReport {
  question: string;
  answer: string;
  reason: string;
  created_at: string;
}

export interface PrivacyInfo {
  contact: string;
}

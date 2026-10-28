export function leftText(left: number): string {
  if (left < 0) {
    return `${-left}일 지남`;
  }
  if (left === 0) {
    return "오늘까지";
  }
  return `${left}일`;
}

export function stampText(left: number): string {
  return left === 0 ? "오늘" : `${left}일`;
}

export function clock(seconds: number): string {
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = String(seconds % 60).padStart(2, "0");
  if (d > 0) {
    return h > 0 ? `${d}일 ${h}시간` : `${d}일`;
  }
  if (h > 0) {
    return `${h}:${String(m).padStart(2, "0")}:${s}`;
  }
  return `${m}:${s}`;
}

export function todayString(now: Date = new Date()): string {
  return [now.getFullYear(), String(now.getMonth() + 1).padStart(2, "0"), String(now.getDate()).padStart(2, "0")].join("-");
}

export function boxDate(now: Date = new Date()): string {
  return `${now.getFullYear() + 2}.${String(now.getMonth() + 1).padStart(2, "0")}.${String(now.getDate()).padStart(2, "0")}`;
}

const DIGIT_HAS_FINAL = "1101001110";

// 마지막 글자에 받침이 있는지. 한글도 숫자도 아니면 모름(null)
function hasFinal(word: string): boolean | null {
  const last = word.trim().slice(-1);
  const code = last.charCodeAt(0) - 0xac00;
  if (code >= 0 && code < 11172) {
    return code % 28 !== 0;
  }
  if (last >= "0" && last <= "9") {
    return DIGIT_HAS_FINAL[Number(last)] === "1";
  }
  return null;
}

function withParticle(word: string, afterFinal: string, afterVowel: string): string {
  const final = hasFinal(word);
  return word + (final === null ? `${afterFinal}(${afterVowel})` : final ? afterFinal : afterVowel);
}

export function withObjectParticle(word: string): string {
  return withParticle(word, "을", "를");
}

export function withSubjectParticle(word: string): string {
  return withParticle(word, "이", "가");
}

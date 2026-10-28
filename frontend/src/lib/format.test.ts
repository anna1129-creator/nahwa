import { expect, test } from "vitest";
import { boxDate, clock, leftText, stampText, todayString, withObjectParticle, withSubjectParticle } from "./format";

test("남은 날 글자", () => {
  expect(leftText(-3)).toBe("3일 지남");
  expect(leftText(0)).toBe("오늘까지");
  expect(leftText(14)).toBe("14일");
});

test("가장 급한 화장품 도장 글자", () => {
  expect(stampText(0)).toBe("오늘");
  expect(stampText(3)).toBe("3일");
});

test("정원 남은 시간은 서버의 garden.clock 과 같은 모양", () => {
  expect(clock(192)).toBe("3:12");
  expect(clock(3725)).toBe("1:02:05");
  expect(clock(86400 * 2 + 3600 * 5)).toBe("2일 5시간");
  expect(clock(86400 * 3)).toBe("3일");
});

test("날짜 글자", () => {
  const day = new Date(2026, 9, 7);
  expect(todayString(day)).toBe("2026-10-07");
  expect(boxDate(day)).toBe("2028.10.07");
});

test("이름 뒤에 을/를", () => {
  expect(withObjectParticle("벨벳 틴트")).toBe("벨벳 틴트를");
  expect(withObjectParticle("수분 크림")).toBe("수분 크림을");
  expect(withObjectParticle("크림 2")).toBe("크림 2를");
  expect(withObjectParticle("세럼 3")).toBe("세럼 3을");
  expect(withObjectParticle("Lip Oil")).toBe("Lip Oil을(를)");
});

test("이름 뒤에 이/가", () => {
  expect(withSubjectParticle("니난몬")).toBe("니난몬이");
  expect(withSubjectParticle("쫀득이")).toBe("쫀득이가");
  expect(withSubjectParticle("Lip Oil")).toBe("Lip Oil이(가)");
});

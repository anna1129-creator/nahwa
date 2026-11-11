import { describe, expect, it } from "vitest";
import { findPao, pickLines } from "./ocr";

describe("findPao", () => {
  it("통에 적힌 12M 을 숫자로", () => {
    expect(findPao("ROUND LAB\n12M\n200ml")).toBe(12);
    expect(findPao("개봉 후 6개월")).toBe(6);
    expect(findPao("24 M")).toBe(24);
  });

  it("I 나 l 로 잘못 읽은 1 도 고쳐서", () => {
    expect(findPao("I2M")).toBe(12);
    expect(findPao("l8M")).toBe(18);
  });

  it("용량(ml · ML)이나 큰 숫자는 사용기간이 아님", () => {
    expect(findPao("50ml")).toBeNull();
    expect(findPao("150ML")).toBeNull();
    expect(findPao("120M")).toBeNull();
    expect(findPao("글자 없음")).toBeNull();
  });
});

describe("pickLines", () => {
  it("빈 줄 · 기호만 있는 줄 · 같은 줄은 빼고 띄어쓰기를 정리", () => {
    expect(pickLines("라운드랩\n\n|  ~\n독도   토너\n라운드랩\nA")).toEqual(["라운드랩", "독도 토너"]);
  });

  it("너무 긴 줄은 빼고 열두 줄까지", () => {
    const many = Array.from({ length: 20 }, (_, i) => `줄${i}`).join("\n");
    expect(pickLines(many)).toHaveLength(12);
    expect(pickLines("가".repeat(41))).toEqual([]);
  });
});

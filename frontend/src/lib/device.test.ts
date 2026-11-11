import { afterEach, describe, expect, it } from "vitest";
import { inAppBrowser, isIos } from "./device";

const IPHONE_SAFARI = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1";
const IPHONE_KAKAO = IPHONE_SAFARI + " KAKAOTALK 10.8.5";
const IPHONE_INSTAGRAM = IPHONE_SAFARI + " Instagram 350.0.0";
const ANDROID_CHROME = "Mozilla/5.0 (Linux; Android 12; LM-Q315N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36";

const original = navigator.userAgent;

function pretend(ua: string) {
  Object.defineProperty(navigator, "userAgent", { value: ua, configurable: true });
}

afterEach(() => pretend(original));

describe("isIos", () => {
  it("아이폰은 맞고 안드로이드는 아님", () => {
    pretend(IPHONE_SAFARI);
    expect(isIos()).toBe(true);
    pretend(ANDROID_CHROME);
    expect(isIos()).toBe(false);
  });
});

describe("inAppBrowser", () => {
  it("카카오톡 · 인스타그램 안의 브라우저를 알아봄", () => {
    pretend(IPHONE_KAKAO);
    expect(inAppBrowser()).toBe("kakao");
    pretend(IPHONE_INSTAGRAM);
    expect(inAppBrowser()).toBe("other");
    pretend(IPHONE_SAFARI);
    expect(inAppBrowser()).toBeNull();
  });
});

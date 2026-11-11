// 아이폰 · 아이패드인지, 홈 화면에 추가한 앱으로 열렸는지, 카카오톡 같은 앱 안의 브라우저인지

type InAppBrowser = "kakao" | "other" | null;

export function isIos(): boolean {
  const ua = navigator.userAgent;
  return /iPhone|iPad|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
}

export function isStandalone(): boolean {
  return Boolean((navigator as Navigator & { standalone?: boolean }).standalone) || window.matchMedia("(display-mode: standalone)").matches;
}

export function inAppBrowser(): InAppBrowser {
  const ua = navigator.userAgent;
  if (/KAKAOTALK/i.test(ua)) {
    return "kakao";
  }
  if (/NAVER\(inapp|Instagram|FBAN|FBAV|Line\/|DaumApps|everytimeApp|BAND\//i.test(ua)) {
    return "other";
  }
  return null;
}

// 카카오톡 안의 브라우저에서 지금 주소를 기본 브라우저(아이폰은 Safari)로 다시 연다
export function openInSafari(): void {
  window.location.href = `kakaotalk://web/openExternal?url=${encodeURIComponent(window.location.href)}`;
}

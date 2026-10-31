// Play 에서 받은 앱(TWA) 안에서 열렸는지. 아이폰의 "홈 화면에 추가"도 standalone 이지만 Play 앱이 아니라서 뺀다
export function isInstalledApp(): boolean {
  if ((navigator as Navigator & { standalone?: boolean }).standalone) {
    return false;
  }
  return window.matchMedia("(display-mode: standalone)").matches || document.referrer.startsWith("android-app://");
}

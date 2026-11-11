import { useState } from "react";
import { GlassMon } from "../../components/mascot/GlassMon";
import { inAppBrowser, isIos, isStandalone, openInSafari } from "../../lib/device";
import { glass } from "../../lib/glass";
import { readLocal, writeLocal } from "../../lib/safeStorage";
import "./install.css";

const LATER_KEY = "nahwa.iosInstall.later";
const LATER_DAYS = 7;

function hiddenForNow(): boolean {
  const until = Number(readLocal(LATER_KEY) ?? 0);
  return Date.now() < until;
}

// 아이폰에서 아직 홈 화면에 추가하지 않았을 때만 보이는 설치 안내. 아이폰은 설치 단추가 없어서 순서를 알려 준다
export function IosInstall() {
  const [hidden, setHidden] = useState(() => !isIos() || isStandalone() || hiddenForNow());
  const [copied, setCopied] = useState(false);
  if (hidden) {
    return null;
  }
  const inApp = inAppBrowser();

  const later = () => {
    writeLocal(LATER_KEY, String(Date.now() + LATER_DAYS * 24 * 60 * 60 * 1000));
    setHidden(true);
  };
  const copy = () => {
    navigator.clipboard?.writeText(window.location.origin).then(() => setCopied(true)).catch(() => setCopied(false));
  };

  return (
    <div className={glass("card", "clear", "ios")}>
      <div className="ios-head">
        <GlassMon size={46} mood="hi" />
        <b>아이폰에 나화 설치하기</b>
      </div>
      {inApp === "kakao" && (
        <>
          <p>카카오톡 안에서는 설치할 수 없어요. Safari로 열어서 설치해 주세요.</p>
          <button type="button" className={glass("pill", "apricot", "ios-go")} onClick={openInSafari}>Safari로 열기</button>
        </>
      )}
      {inApp === "other" && (
        <>
          <p>이 앱 안에서는 설치할 수 없어요. 메뉴(<b>···</b>)에서 <b>Safari로 열기</b>를 누르거나, 주소를 복사해 Safari에 붙여 넣어 주세요.</p>
          <button type="button" className={glass("pill", "apricot", "ios-go")} onClick={copy}>{copied ? "복사했어요" : "주소 복사"}</button>
        </>
      )}
      {inApp === null && (
        <ol>
          <li>화면 아래의 <b>공유</b> 단추(네모에 위 화살표)를 눌러요. 안 보이면 <b>···</b>를 먼저 눌러요.</li>
          <li><b>홈 화면에 추가</b>를 눌러요.</li>
          <li>오른쪽 위의 <b>추가</b>를 누르면 홈 화면에 나화가 생겨요.</li>
        </ol>
      )}
      <p className="ios-note">설치한 나화를 처음 열면 한 번 더 로그인해 주세요.</p>
      <button type="button" className="ios-later" onClick={later}>나중에 할게요</button>
    </div>
  );
}

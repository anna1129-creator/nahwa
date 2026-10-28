import { useEffect, useState } from "react";
import { getAlarms } from "../api/endpoints";
import { useMe } from "../app/MeContext";
import { Icon } from "../components/Icon";
import { GlassMon } from "../components/mascot/GlassMon";
import { Page } from "../components/layout/Page";
import "../features/alarm/alarm.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";
import { canPush, currentSubscription, dropSubscription, turnOn } from "../lib/push";

type AlarmState = "checking" | "on" | "off";

export default function AlarmPage() {
  const { me } = useMe();
  const { data } = useApi(getAlarms);
  const [state, setState] = useState<AlarmState>("checking");
  const [message, setMessage] = useState("");
  const key = me?.vapid_key ?? "";

  const check = () => {
    if (!canPush) {
      setMessage("이 브라우저에서는 알림을 쓸 수 없어요. 아이폰은 홈 화면에 추가한 뒤에 켤 수 있어요.");
      setState("off");
      return;
    }
    currentSubscription(key).then((sub) => setState(sub ? "on" : "off"));
  };

  useEffect(() => {
    if (me) {
      check();
    }
  }, [me]);

  const on = () => {
    if (!canPush) {
      return;
    }
    turnOn(key).then((result) => {
      if (result === "blocked") {
        setMessage("알림이 막혀 있어요. 브라우저 설정에서 이 사이트의 알림을 허용해 주세요.");
      }
      check();
    });
  };

  return (
    <Page title="알림">
      {state === "checking" && <p className="small">알림 상태를 확인하고 있어요...</p>}
      {state === "off" && (
        <div>
          <div className="al-mon"><GlassMon mood="sweat" size={120} className="bob" /></div>
          <div className="lead"><b>알림이 꺼져 있어요</b></div>
          <div className={glass("card", "clear", "step")}><i className={glass("circle", "custard")}>1</i>끝나기 2주 전, 1주 전, 마지막 날에 알려 드려요</div>
          <div className={glass("card", "clear", "step")}><i className={glass("circle", "custard")}>2</i>하루에 한 번, 저녁 8시쯤에만 보내요</div>
          <button type="button" className={glass("pill", "apricot", "save")} onClick={on}>알림 켜기</button>
          <p className="small">{message}</p>
        </div>
      )}
      {state === "on" && (
        <div>
          <div className={glass("card", "butter", "al-card")}>
            <div className="row">
              <span className={glass("circle", "custard", "al-ic")}><Icon name="ic_bell" size={30} /></span>
              <div className="grow">
                <div className="name">알림이 켜져 있어요</div>
                <div className="brand">매일 저녁 8시쯤 · 하루에 한 번만</div>
              </div>
              <button type="button" className={glass("pill", "clear", "al-off")} onClick={() => dropSubscription().then(check)}>끄기</button>
            </div>
          </div>
          <h2 className="sec">앞으로 올 알림</h2>
          {data && data.coming.length === 0 && <p className="small">아직 올 알림이 없어요. 화장품을 등록하면 여기에 보여요.</p>}
          {data?.coming.map((row, i) => (
            <div key={i} className={glass("card", "clear", "al-card")}>
              <div className="row">
                <span className={glass("pill", "custard", "pill")}>{row.when}</span>
                <div className="grow"><div className="name">{row.name}</div><div className="brand">{row.text}</div></div>
              </div>
            </div>
          ))}
          <p className="small">끝나기 2주 전, 1주 전, 마지막 날에 알려 드려요.</p>
        </div>
      )}
    </Page>
  );
}

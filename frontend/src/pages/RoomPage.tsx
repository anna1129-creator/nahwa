import { useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { getRoom } from "../api/endpoints";
import { Icon } from "../components/Icon";
import { GlassMon } from "../components/mascot/GlassMon";
import { Page } from "../components/layout/Page";
import "../features/room/room.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";
import { isSoundOn, sfx, toggleSound } from "../lib/sound";

function RoomCard({ to, art, title, sub }: { to: string; art: ReactNode; title: string; sub: string }) {
  return (
    <Link className={glass("card", "clear", "rm-card")} to={to}>
      <span className={glass("tile", "milk", "rm-ic")}>{art}</span>
      <span className="grow">{title}<small>{sub}</small></span>
      <span className="rm-go">›</span>
    </Link>
  );
}

export default function RoomPage() {
  const { data } = useApi(getRoom);
  const [sound, setSound] = useState(isSoundOn());
  const grow = data && data.score > 0 ? `꽃 키우기 · ${data.score}점` : "꽃 키우기";
  return (
    <Page title="나화몬 방" bodyClass="bgm">
      <div className={glass("card", "clear", "rm-scene")}>
        <button type="button" className={glass("pill", sound ? "custard" : "clear", "rm-sound")} aria-pressed={sound} onClick={() => setSound(toggleSound())}>
          {sound ? "♪ 소리 끄기" : "♪ 소리 켜기"}
        </button>
        <div className={glass("tile", "vanilla", "rm-frame")}><Icon name="g_daisy" size={34} /></div>
        <div className="rm-rug" />
        <div className="rm-who a" onClick={() => sfx("mon")}>
          <span className={glass("pill", "clear", "rm-say")}>나와몬~ <i>♥</i></span><GlassMon mood="hi" size={124} className="bob" /><span className={glass("pill", "custard", "rm-name")}>나화몬</span>
        </div>
        <div className="rm-who b" onClick={() => sfx("nawa")}>
          <span className={glass("pill", "clear", "rm-say")}>…</span><GlassMon who="nawa" size={118} className="bob slow" /><span className={glass("pill", "clear", "rm-name")}>나와몬</span>
        </div>
      </div>
      <RoomCard to="/story" art={<GlassMon who="nawa" size={42} />} title="나화 이야기" sub="만화" />
      <RoomCard to="/quiz" art={<Icon name="q_rabbit" size={46} />} title="심리테스트" sub={`재미로 보는 테스트 ${data?.tests ?? 2}개`} />
      <RoomCard to="/garden" art={<Icon name="g_tulip" size={34} />} title="나화몬 정원" sub={grow} />
      <RoomCard to="/fortune" art={<Icon name="ic_cookie_thin" size={42} />} title="오늘의 포춘쿠키" sub="하루에 하나" />
    </Page>
  );
}

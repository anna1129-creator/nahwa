import { Link } from "react-router-dom";
import { Icon } from "../components/Icon";
import { Logo } from "../components/layout/Header";
import { Page } from "../components/layout/Page";
import { BoxProduct } from "../features/story/BoxProduct";
import { Cut, Toon } from "../features/story/Toon";
import { GlassMon } from "../components/mascot/GlassMon";
import { glass } from "../lib/glass";

const TOTAL = 5;

export default function WelcomePage() {
  return (
    <Page bare bodyClass="welcome">
      <div className="top">
        <Logo />
        <Link className={glass("pill", "clear", "skip")} to="/">건너뛰기</Link>
      </div>
      <Toon>
        <Cut n={1} total={TOTAL}>
          <div className="cap">가입을 축하해요!</div>
          <div className="pic"><GlassMon mood="hi" size={150} className="bob" /></div>
          <div className="sb">시작하기 전에<br /><b>퀴즈 하나</b>만 풀어 봐요!</div>
        </Cut>
        <Cut n={2} total={TOTAL}>
          <div className="cap">날짜가 두 개 있어요</div>
          <div className="pic">
            <BoxProduct pao="pao_12" />
            <div className="tags">
              <div className="tagl">① <b>상자 날짜</b><br />뜯기 전까지</div>
              <div className="tagl">② <b>통 그림</b><br />뜯은 뒤 12개월</div>
            </div>
          </div>
          <div className="big">상자 아래를 보면 두 가지가<br /><b>같이</b> 적혀 있어요.</div>
        </Cut>
        <Cut n={3} total={TOTAL}>
          <div className="cap">더 써도 될까요?</div>
          <div className="pic"><BoxProduct pao="pao_6" big /></div>
          <div className="big">상자 날짜는 <b>2년 남은</b> 크림.<br /><b>8개월 전</b>에 뜯었어요.</div>
          <div><a className="pick" href="#cut4">써도 돼요</a><a className="pick" href="#cut4">이제 그만</a></div>
        </Cut>
        <Cut n={4} total={TOTAL}>
          <div className="cap">정답은 "이제 그만"</div>
          <div className="pic"><Icon name="pao_6" size={130} /><div className="eq">뜯고<br />6개월</div></div>
          <div className="big">뜯은 뒤에는 상자 날짜가 아니라<br /><b>이 그림</b>이 기한이에요.<br />벌써 두 달이 지났어요.</div>
          <div><span className="pick">써도 돼요</span><span className="pick on">이제 그만</span></div>
        </Cut>
        <Cut n={5} total={TOTAL} next={false}>
          <div className="cap">그래서 나화가 있어요</div>
          <div className="pic"><Icon name="ic_bell" size={64} /><GlassMon mood="happy" size={120} /></div>
          <div className="sb"><b>뜯은 날</b>을 기억했다가<br />지나기 전에 알려 줄게요.</div>
          <Link className={glass("pill", "apricot", "go")} to="/photo">첫 화장품 등록하기</Link>
          <Link className="later" to="/">나중에 할게요</Link>
        </Cut>
      </Toon>
    </Page>
  );
}

import { Link, useSearchParams } from "react-router-dom";
import { Logo } from "../components/layout/Header";
import { Page } from "../components/layout/Page";
import { GlassMon } from "../components/mascot/GlassMon";
import { IosInstall } from "../features/install/IosInstall";
import "../features/login/login.css";
import { glass } from "../lib/glass";

// 로그인 전 첫 화면. 구글 로그인 단추는 서버 주소(/login/google)로 넘어간다
export default function LoginPage() {
  const [query] = useSearchParams();
  return (
    <Page bare bodyClass="login">
      <div className="lg">
        <Logo />
        <GlassMon mood="hi" size={132} className="bob" />
        <div className="lg-mean"><b>나</b>만의 <b>화</b>장대</div>
        {query.has("fail") && <div className="lg-fail">로그인이 끝나지 않았어요. 한 번 더 눌러 주세요.</div>}
        <IosInstall />
        <a className={glass("pill", "apricot", "lg-go")} href="/login/google">Google로 로그인</a>
        <p className="small">공용 컴퓨터라면 사용 후<br />구글 계정에서도 로그아웃하세요</p>
        <p className="small"><Link to="/privacy">개인정보처리방침</Link></p>
      </div>
    </Page>
  );
}

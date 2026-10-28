import { Link } from "react-router-dom";
import { getPrivacy } from "../api/endpoints";
import { Logo } from "../components/layout/Header";
import { Page } from "../components/layout/Page";
import { PolicyText } from "../features/privacy/PolicyText";
import "../features/privacy/privacy.css";
import { useApi } from "../hooks/useApi";
import { glass } from "../lib/glass";

// 로그인하지 않아도 볼 수 있는 화면 (스토어 등록에 쓰는 주소)
export default function PrivacyPage() {
  const { data } = useApi(getPrivacy);
  return (
    <Page bare bodyClass="privacy">
      <div className="top">
        <Logo />
        <Link className={glass("pill", "clear", "skip")} to="/">나화로</Link>
      </div>
      <h1>개인정보처리방침</h1>
      <div className={glass("card", "clear")}>
        <PolicyText contact={data?.contact ?? ""} />
      </div>
    </Page>
  );
}

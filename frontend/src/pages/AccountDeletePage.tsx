import { Link } from "react-router-dom";
import { deleteAccount } from "../api/endpoints";
import { Page } from "../components/layout/Page";
import { Note } from "../components/Note";
import "../features/cosmetics/delete.css";
import { glass } from "../lib/glass";

export default function AccountDeletePage() {
  const remove = () => deleteAccount().then(() => {
    window.location.href = "/login";
  });
  return (
    <Page title="나화 계정을 지울까요?">
      <Note mood="sweat">계정을 삭제하면 아래 정보가 바로 지워지고 되돌릴 수 없어요</Note>
      <ul className={glass("card", "clear", "ad-list")}>
        <li>내 화장대에 등록한 화장품</li>
        <li>삭제한 화장품 기록</li>
        <li>알림 설정</li>
      </ul>
      <p className="small ad-p">구글 계정은 그대로 남아요. 따로 보관하는 정보는 없어요.</p>
      <button type="button" className={glass("pill", "apricot", "save")} onClick={remove}>계정 삭제</button>
      <Link className="later" to="/">취소</Link>
    </Page>
  );
}

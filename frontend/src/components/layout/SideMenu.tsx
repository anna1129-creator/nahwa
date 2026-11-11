import { Link } from "react-router-dom";
import { useMe } from "../../app/MeContext";
import { glass } from "../../lib/glass";
import { logout } from "../../lib/push";

interface SideMenuProps {
  open: boolean;
  onClose: () => void;
}

const LINKS = [
  ["/list", "내 화장대"],
  ["/chat", "나화몬에게 말하기"],
  ["/photo", "사진으로 등록"],
  ["/add", "직접 입력"],
  ["/story", "나화 이야기"],
  ["/garden", "나화몬 정원"],
] as const;

export function SideMenu({ open, onClose }: SideMenuProps) {
  const state = open ? " open" : "";
  const { me } = useMe();
  return (
    <>
      <nav className={glass("card", "clear", "menu" + state)} aria-hidden={!open}>
        {LINKS.map(([to, label]) => (
          <Link key={to} to={to} onClick={onClose}>{label}</Link>
        ))}
        <div className="menu-sub">
          {me?.admin && <Link to="/admin" onClick={onClose}>관리자</Link>}
          <Link to="/privacy" onClick={onClose}>개인정보처리방침</Link>
          <a href="/logout" onClick={(event) => { event.preventDefault(); logout(); }}>로그아웃</a>
          <Link to="/account/delete" onClick={onClose}>계정 삭제</Link>
        </div>
      </nav>
      <div className={"menu-close" + state} onClick={onClose} />
    </>
  );
}

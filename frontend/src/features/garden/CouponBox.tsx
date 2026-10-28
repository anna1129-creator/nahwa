import { Link } from "react-router-dom";
import type { Garden } from "../../api/types";
import { Icon } from "../../components/Icon";
import { glass } from "../../lib/glass";

interface CouponBoxProps {
  garden: Garden;
  onCoupon: () => void;
  onTicket: () => void;
}

export function CouponBox({ garden, onCoupon, onTicket }: CouponBoxProps) {
  const need = garden.rules.coupon_every;
  const fill = Math.min(100, Math.floor((garden.score * 100) / need));
  return (
    <div className={glass("card", garden.can_make ? "butter" : "clear", "g-cp")}>
      <div className="g-cp-top">
        <span>
          {garden.can_make
            ? <><b>{need}점</b>을 모았어요! 무엇으로 바꿀까요?</>
            : <>바꾸기까지 <b>{garden.score} / {need}점</b></>}
        </span>
      </div>
      <div className="g-bar"><i style={{ width: `${fill}%` }} /></div>
      {garden.can_make ? (
        <div className="g-swap">
          <button type="button" className={glass("tile", "custard", "g-cp-btn")} onClick={onCoupon}><Icon name="g_coupon" size={50} />뽑기 쿠폰</button>
          <button type="button" className={glass("tile", "custard", "g-cp-btn")} onClick={onTicket}><Icon name="g_ticket" size={50} />테스트 티켓</button>
        </div>
      ) : (
        <span className="g-cp-wait">{need - garden.score}점 더 모으면 뽑기 쿠폰이나 테스트 티켓으로 바꿀 수 있어요</span>
      )}
      <div className="g-have">
        가진 것: <Link to="/fortune">뽑기 쿠폰 <b>{garden.coupons}</b>장 ›</Link>
        <Link to="/quiz">테스트 티켓 <b>{garden.tickets}</b>장 ›</Link>
      </div>
    </div>
  );
}

export function RewardNote({ reward }: { reward: Garden["reward"] }) {
  if (reward === "coupon") {
    return (
      <div className={glass("card", "custard", "g-win")}>
        <Icon name="g_coupon" size={84} />
        <div><b>뽑기 쿠폰 1장이 생겼어요!</b><br /><Link to="/fortune">포춘쿠키 하나 더 열러 가기</Link></div>
      </div>
    );
  }
  if (reward === "ticket") {
    return (
      <div className={glass("card", "custard", "g-win")}>
        <Icon name="g_ticket" size={84} />
        <div><b>테스트 티켓 1장이 생겼어요!</b><br /><Link to="/quiz">심리테스트 하러 가기</Link></div>
      </div>
    );
  }
  return null;
}

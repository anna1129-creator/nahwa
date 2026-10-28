"""점수와 바꾸기: 꽃으로 쌓은 점수를 뽑기 쿠폰(포춘쿠키 하나 더)이나 테스트 티켓(심리테스트 한 번)으로 바꾸고 쓴다"""
from datetime import datetime

from game.garden import tables
from game.garden.rules import COUPON_EVERY


def points(score, made):
    """지금 가진 점수. 꽃으로 쌓은 점수에서 쿠폰·티켓으로 바꾼 만큼(한 장에 100점)을 뺀다. made 는 바꾼 장수"""
    return score - made * COUPON_EVERY


def can_make(score, made):
    """쿠폰이나 티켓 한 장으로 바꿀 만큼 점수가 모였나"""
    return points(score, made) >= COUPON_EVERY


def coupons(made, used):
    """쓸 수 있는 뽑기 쿠폰 수. 바꾼 것에서 쓴 것을 뺀다."""
    return max(0, made - used)


def score(user_id):
    """지금 가진 점수만 본다. load 와 달리 씨앗을 주지 않는다 (나화몬 방에서 점수만 보여 줄 때 씀)."""
    conn = tables.connect()
    row = conn.execute("SELECT score, coupons_made, tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return points(row["score"], tables.made(row))


def coupon_count(user_id):
    """쓸 수 있는 뽑기 쿠폰 수 (포춘쿠키 화면에서 씀). load 와 달리 씨앗을 주지 않는다."""
    conn = tables.connect()
    row = conn.execute("SELECT coupons_made, coupons_used FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return coupons(row["coupons_made"], row["coupons_used"])


def _exchange(user_id, column):
    """점수 100점을 쿠폰(coupons_made)이나 티켓(tickets_made) 한 장으로 바꾼다. 점수가 모자라면 아무 일도 하지 않는다."""
    conn = tables.connect()
    row = conn.execute("SELECT score, coupons_made, tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    ok = row is not None and can_make(row["score"], tables.made(row))
    if ok:
        conn.execute(f"UPDATE garden_stats SET {column} = {column} + 1 WHERE user_id=?", (user_id,))
        conn.commit()
    conn.close()
    return ok


def make_coupon(user_id):
    """점수 100점을 뽑기 쿠폰 한 장으로 바꾼다."""
    return _exchange(user_id, "coupons_made")


def make_ticket(user_id):
    """점수 100점을 테스트 티켓 한 장으로 바꾼다."""
    return _exchange(user_id, "tickets_made")


def tickets_made(user_id):
    """정원에서 바꾼 테스트 티켓 수 (쓴 수는 content/quiz.py 가 센다)"""
    conn = tables.connect()
    row = conn.execute("SELECT tickets_made FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return 0
    return row["tickets_made"]


def use_coupon(user_id, now=None):
    """뽑기 쿠폰 한 장을 쓴다. 오늘 쿠폰으로 연 것이 몇 번째인지 돌려준다. 쿠폰이 없으면 0."""
    now = now or datetime.now()
    today = now.strftime("%Y-%m-%d")
    conn = tables.connect()
    row = conn.execute("SELECT * FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    count = 0
    if row is not None and coupons(row["coupons_made"], row["coupons_used"]) > 0:
        count = 1
        if row["coupon_day"] == today:
            count = row["coupon_today"] + 1
        conn.execute("UPDATE garden_stats SET coupons_used = coupons_used + 1, coupon_day = ?, coupon_today = ? WHERE user_id=?",
                     (today, count, user_id))
        conn.commit()
    conn.close()
    return count


def extra_today(user_id, now=None):
    """오늘 쿠폰으로 더 연 수. 날이 바뀌면 0 으로 돌아간다."""
    now = now or datetime.now()
    conn = tables.connect()
    row = conn.execute("SELECT coupon_day, coupon_today FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None or row["coupon_day"] != now.strftime("%Y-%m-%d"):
        return 0
    return row["coupon_today"]

"""
화장품 만료일을 계산하는 코드
개봉일자와 pao의 합 구하기
"""
from datetime import date,timedelta
import calendar


def to_date(a):
    b = a.split("-")
    d = date(int(b[0]), int(b[1]), int(b[2]))
    return d

def day_ago(day:int, base = None):
    if base is None:#함수가 실행될 때 날짜로
        base = date.today()
    result = base - timedelta(days = day)
    return result

def add_month(a, pao):
    y = a.year
    m = a.month
    d = a.day
    m = m + pao
    while m > 12:
        m = m - 12
        y += 1
    # 없는 날짜는 그 달의 마지막 날로 당기기로 결정
    # 1번째 이유: 1월 31일의 한 달 뒤는 3월 1일로 하면 (1->3) 사용자들이 자연스럽지 못하다고 느낄 것 같다.
    # 2번째 이유: 안정성 때문에, 늦게 알리면 상한 화장품을 쓰게 되지만 일찍은 위험도가 낮아진다.

    lastday_m = calendar.monthrange(y, m)
    if d > lastday_m[1]:
        d = lastday_m[1]
    return date(y, m, d)


def expiry_list(cosmetic):
    expiry = []
    for c in cosmetic:
        item = {}
        open_day = to_date(c["open"])
        item["name"] = c["name"]
        expi = add_month(open_day, c["pao_month"])
        item["expiry"] = expi
        exp = (expi - date.today()).days
        item["left"] = exp
        expiry.append(item)
    expiry = sorted(expiry, key=lambda x: x["left"])
    return expiry

def days_open(open_day):
    opened = to_date(open_day)
    openD = (date.today()-opened).days
    return openD

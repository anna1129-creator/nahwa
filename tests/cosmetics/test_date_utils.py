from datetime import date
from cosmetics import date_utils

def test_to_date():
    결과 = date_utils.to_date("2026-09-25")
    assert 결과 == date(2026, 9, 25)

def test_day_ago_5일전():
    결과 = date_utils.day_ago(5, base=date(2026, 9, 10))
    assert 결과 == date(2026, 9, 5)

def test_add_month_일반():
    결과 = date_utils.add_month(date(2026,1,15),6)
    assert 결과 == date(2026, 7, 15)

def test_add_month_해넘김():
    결과 = date_utils.add_month(date(2026,10,15),6)
    assert 결과 == date(2027, 4, 15)

def test_add_month_feb():
    결과 = date_utils.add_month(date(2026,1,31),1)
    assert 결과 == date(2026, 2, 28)

def test_add_month_윤년():
    결과 = date_utils.add_month(date(2028,1,31),1)
    assert 결과 == date(2028, 2, 29)

def test_add_month_1y():
    결과 = date_utils.add_month(date(2026,3,10),12)
    assert 결과 == date(2027, 3, 10)

def test_add_month_0():
    결과 = date_utils.add_month(date(2026,1,15),0)
    assert 결과 == date(2026, 1, 15)




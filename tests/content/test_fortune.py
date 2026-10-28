from datetime import date
from content import fortune

DAY = date(2026, 10, 4)


def test_같은_사람은_같은_날_같은_글귀():
    assert fortune.pick(7, DAY) == fortune.pick(7, DAY)


def test_쿠폰으로_더_연_쿠키는_오늘_글귀와_다르다():
    first = fortune.pick(7, DAY)
    extras = [fortune.pick(7, DAY, n) for n in range(1, 11)]
    assert first not in extras
    assert len(set(extras)) == 10


def test_더_연_쿠키도_다시_보면_같은_글귀():
    assert fortune.pick(7, DAY, 2) == fortune.pick(7, DAY, 2)


def test_글귀는_목록에_있는_것():
    assert fortune.pick(7, DAY, 3) in fortune.FORTUNES

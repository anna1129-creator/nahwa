from datetime import datetime, timedelta
from game import garden

T0 = datetime(2026, 10, 4, 12, 0, 0)


def later(minutes=0, seconds=0):
    return T0 + timedelta(minutes=minutes, seconds=seconds)


def test_방금_심은_씨앗은_기다린다():
    assert garden.stage("daisy", T0, None, None, later(seconds=10)) == ("seed", 290)


def test_1단계가_끝나면_물을_줄_수_있다():
    assert garden.stage("daisy", T0, None, None, later(minutes=5)) == ("water", 0)


def test_물을_안_주면_계속_물_주기_단계():
    assert garden.stage("daisy", T0, None, None, later(minutes=500)) == ("water", 0)


def test_첫_물을_준_뒤에는_새싹으로_2단계를_기다린다():
    assert garden.stage("daisy", T0, later(minutes=5), None, later(minutes=15)) == ("sprout", 10 * 60)


def test_2단계가_끝나면_두_번째_물을_줄_수_있다():
    assert garden.stage("daisy", T0, later(minutes=5), None, later(minutes=25)) == ("water2", 0)


def test_두_번째_물을_준_뒤에는_꽃봉오리로_3단계를_기다린다():
    assert garden.stage("daisy", T0, later(minutes=5), later(minutes=25), later(minutes=55)) == ("bud", 30 * 60)


def test_3단계가_끝나면_핀다():
    assert garden.stage("daisy", T0, later(minutes=5), later(minutes=25), later(minutes=85)) == ("bloom", 0)


def test_꽃마다_단계_시간이_다르다():
    # 튤립: 30분 → 6시간 → 하루, 장미: 6시간 → 하루 → 3일
    assert garden.stage("tulip", T0, None, None, later(minutes=29, seconds=30)) == ("seed", 30)
    assert garden.stage("tulip", T0, later(minutes=30), None, later(minutes=30 + 359)) == ("sprout", 60)
    assert garden.stage("rose", T0, later(minutes=360), later(minutes=1800), later(minutes=1800 + 4319)) == ("bud", 60)
    assert garden.stage("rose", T0, later(minutes=360), later(minutes=1800), later(minutes=1800 + 4320)) == ("bloom", 0)


def test_정해_둔_시간과_점수():
    assert garden.KINDS["daisy"][1:] == ((5, 20, 60), 5)
    assert garden.KINDS["tulip"][1:] == ((30, 360, 1440), 25)
    assert garden.KINDS["rose"][1:] == ((360, 1440, 4320), 70)


def test_오래_걸리는_꽃일수록_점수가_높다():
    by_time = sorted(garden.KINDS.values(), key=lambda k: sum(k[1]))
    points = [k[2] for k in by_time]
    assert points == sorted(points) and len(set(points)) == len(points)


def test_시계_모양():
    assert garden.clock(192) == "3:12"
    assert garden.clock(5) == "0:05"
    assert garden.clock(3725) == "1:02:05"
    assert garden.clock(2 * 86400 + 5 * 3600 + 10) == "2일 5시간"
    assert garden.clock(86400 + 59) == "1일"


def test_기다리는_시간을_짧게_적는다():
    assert [garden.wait_text(m) for m in (5, 20, 60, 360, 1440, 4320)] == ["5분", "20분", "1시간", "6시간", "하루", "3일"]


def test_쿠폰으로_바꾸면_점수가_100점_줄어든다():
    assert garden.points(250, 0) == 250
    assert garden.points(250, 1) == 150
    assert garden.points(250, 2) == 50


def test_100점이_모여야_쿠폰으로_바꿀_수_있다():
    assert not garden.can_make(99, 0)
    assert garden.can_make(100, 0)
    assert not garden.can_make(150, 1)      # 한 번 바꿔서 50점 남음
    assert garden.can_make(250, 1)


def test_쓸_수_있는_쿠폰은_바꾼_것에서_쓴_것을_뺀_수():
    assert garden.coupons(0, 0) == 0
    assert garden.coupons(2, 0) == 2
    assert garden.coupons(2, 1) == 1
    assert garden.coupons(1, 3) == 0        # 음수가 되지 않는다


def _빈_정원(tmp_path, monkeypatch):
    """진짜 화장대를 건드리지 않게, 테스트마다 빈 DB 파일을 따로 쓴다"""
    from db import storage
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "garden.db"))
    return storage


def test_딴_꽃은_종류와_시각이_꽃다발_통에_남는다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    garden.load(1, T0)
    garden.plant(1, 0, "daisy", T0)
    garden.water(1, 0, later(5))
    garden.water(1, 0, later(25))
    assert garden.pick(1, 0, later(85)) == 5
    assert garden.picks(1) == ([("daisy", later(85))], 0)


def test_기록이_생기기_전에_딴_꽃은_수만_센다(tmp_path, monkeypatch):
    storage = _빈_정원(tmp_path, monkeypatch)
    garden.load(1, T0)
    conn = storage.connect()
    conn.execute("UPDATE garden_stats SET picked = 3 WHERE user_id = 1")
    conn.commit()
    conn.close()
    assert garden.picks(1) == ([], 3)


def test_씨앗_수만_볼_때는_하루_선물을_주지_않는다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    assert garden.seeds(1) == garden.START_SEEDS
    garden.load(1, T0)
    garden.plant(1, 0, "daisy", T0)
    assert garden.seeds(1) == garden.START_SEEDS - 1
    assert garden.seeds(1) == garden.START_SEEDS - 1

from datetime import datetime, timedelta

from game import garden
from game import garden_rpg
from game.garden import luck as garden_luck

T0 = datetime(2026, 10, 27, 12, 0, 0)


def later(minutes=0):
    return T0 + timedelta(minutes=minutes)


def _빈_정원(tmp_path, monkeypatch):
    from db import storage
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "garden.db"))
    garden.load(1, T0)
    return storage


def _핀_데이지(slot=0):
    garden.plant(1, slot, "daisy", T0)
    garden.water(1, slot, later(5))
    garden.water(1, slot, later(25))


def test_레벨에_필요한_경험치는_조금씩_늘어난다():
    assert [garden_rpg.need(n) for n in (1, 2, 3)] == [20, 35, 50]
    assert garden_rpg.level_of(0) == (1, 0, 20)
    assert garden_rpg.level_of(19) == (1, 19, 20)
    assert garden_rpg.level_of(20) == (2, 0, 35)
    assert garden_rpg.level_of(20 + 35 + 10) == (3, 10, 50)


def test_칭호는_레벨에_따라_바뀐다():
    assert garden_rpg.title(1) == "씨앗 정원사"
    assert garden_rpg.title(3) == "새싹 정원사"
    assert garden_rpg.title(12) == "전설의 정원사"


def test_처음에는_그동안_딴_꽃만큼_경험치를_받는다(tmp_path, monkeypatch):
    storage = _빈_정원(tmp_path, monkeypatch)
    conn = storage.connect()
    conn.execute("UPDATE garden_stats SET picked = 10 WHERE user_id = 1")
    conn.commit()
    conn.close()
    state = garden_rpg.state(1, T0)
    assert (state["level"], state["exp"]) == (3, 45)
    assert state["tonics"] == garden_rpg.START_TONICS


def test_레벨이_오르면_씨앗과_짝수_레벨에는_영양제를_받는다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    seeds = garden.seeds(1)
    events = garden_rpg.record(1, "pick", exp=20 + 35, now=T0)
    assert [e["level"] for e in events if e["type"] == "level"] == [2, 3]
    assert garden.seeds(1) == seeds + 2 * garden_rpg.LEVEL_SEEDS
    assert garden_rpg.tonics(1) == garden_rpg.START_TONICS + 1
    assert next(e for e in events if e.get("level") == 3)["unlocked"] == ["해바라기"]


def test_해바라기는_3레벨부터_심을_수_있다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    assert garden_rpg.can_plant(1, "daisy")
    assert not garden_rpg.can_plant(1, "sunflower")
    assert not garden_rpg.can_plant(1, "cactus")
    garden_rpg.record(1, "pick", exp=55, now=T0)
    assert garden_rpg.can_plant(1, "sunflower")


def test_퀘스트는_다_채워야_한_번만_받는다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    for _ in range(2):
        garden_rpg.record(1, "water", now=T0)
    assert garden_rpg.claim(1, "water", T0) == []
    garden_rpg.record(1, "water", now=T0)
    seeds = garden.seeds(1)
    events = garden_rpg.claim(1, "water", T0)
    assert events[0] == {"type": "reward", "quest": "water", "reward": {"seeds": 1, "exp": 10}}
    assert garden.seeds(1) == seeds + 1
    assert garden_rpg.claim(1, "water", T0) == []


def test_네_퀘스트를_다_받아야_보물상자가_열린다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    for action, times in (("water", 3), ("plant", 2), ("pick", 1), ("deliver", 1)):
        for _ in range(times):
            garden_rpg.record(1, action, now=T0)
    assert garden_rpg.claim(1, "chest", T0) == []
    for quest in ("water", "plant", "pick"):
        assert garden_rpg.claim(1, quest, T0)
    assert garden_rpg.claim(1, "chest", T0) == []
    for quest in ("deliver",):
        assert garden_rpg.claim(1, quest, T0)
    state = garden_rpg.state(1, T0)
    assert state["chest"] == {"ready": True, "claimed": False}
    assert garden_rpg.claim(1, "chest", T0)[0]["reward"] == garden_rpg.CHEST
    assert garden_rpg.state(1, T0)["chest"]["claimed"]


def test_날이_바뀌면_퀘스트를_새로_시작한다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    garden_rpg.record(1, "pick", now=T0)
    garden_rpg.claim(1, "pick", T0)
    tomorrow = T0 + timedelta(days=1)
    quests = {q["id"]: q for q in garden_rpg.state(1, tomorrow)["quests"]}
    assert quests["pick"]["done"] == 0 and not quests["pick"]["claimed"]


def test_물을_주면_가끔_벌레가_붙고_쫓기_전에는_물도_뽑기도_안_된다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.1)
    garden.plant(1, 0, "daisy", T0)
    assert garden.water(1, 0, later(5))
    assert garden.load(1, later(25))["plots"][0]["pest"] == garden.PEST_HP["daisy"]
    assert not garden.water(1, 0, later(25))
    assert garden.shoo(1, 0)
    assert not garden.shoo(1, 0)
    assert garden.water(1, 0, later(25))
    assert garden.harvest(1, 0, later(85))["points"] == 0
    garden.shoo(1, 0)
    assert garden.harvest(1, 0, later(85))["points"] > 0


def test_벌레를_쫓으면_가끔_영양제가_떨어진다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    have = garden_rpg.tonics(1)
    monkeypatch.setattr(garden_rpg, "roll", lambda: 0.1)
    events = garden_rpg.record(1, "shoo", now=T0)
    assert {"type": "drop", "item": "tonic"} in events
    assert garden_rpg.tonics(1) == have + 1


def test_영양제는_기다리는_단계를_바로_끝낸다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    garden.plant(1, 0, "rose", T0)
    assert garden.load(1, later(1))["plots"][0]["stage"] == "seed"
    assert garden.tonic(1, 0, later(1))
    assert garden.load(1, later(1))["plots"][0]["stage"] == "water"
    assert not garden.tonic(1, 0, later(1))
    assert garden_rpg.use_tonic(1)
    assert not garden_rpg.use_tonic(1)


def test_희귀_꽃은_점수가_몇_배이고_도감에_남는다(tmp_path, monkeypatch):
    _빈_정원(tmp_path, monkeypatch)
    _핀_데이지(0)
    _핀_데이지(1)
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.01)
    assert garden.harvest(1, 0, later(85)) == {"points": 5 * 3, "kind": "daisy", "rare": "rainbow"}
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.1)
    assert garden.harvest(1, 1, later(85))["rare"] == "shiny"
    assert garden.dex(1) == {("daisy", "rainbow"), ("daisy", "shiny")}
    book = garden_rpg.state(1, later(85))["dex"]
    assert len(book) == len(garden.KINDS) * 3
    assert {b["name"] for b in book if b["found"]} == {"무지개 데이지", "빛나는 데이지"}


def test_꽃점수가_클수록_경험치도_많다():
    assert garden_rpg.pick_exp(5) < garden_rpg.pick_exp(25) < garden_rpg.pick_exp(70)

from datetime import datetime, timedelta

from game import garden
from game import garden_rpg
from game import village
from game.garden import luck as garden_luck
from game.village import orders

T0 = datetime(2026, 10, 28, 12, 0, 0)

# 정원사 레벨을 맞출 때 쌓는 경험치 (need(1) + need(2) + ...)
EXP_FOR = {2: 20, 3: 55, 4: 105, 5: 170, 6: 250, 7: 345, 8: 455}


def later(minutes=0):
    return T0 + timedelta(minutes=minutes)


def _새_마을(tmp_path, monkeypatch, level=1, honey=None):
    from db import storage
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "village.db"))
    garden.load(1, T0)
    if level > 1:
        garden_rpg.record(1, "pick", exp=EXP_FOR[level], now=T0)
    village.state(1, now=T0)
    if honey is not None:
        conn = storage.connect()
        conn.execute("UPDATE village SET honey=? WHERE user_id=1", (honey,))
        conn.commit()
        conn.close()


def _건물(kind, now=T0):
    return next(b for b in village.state(1, now=now)["buildings"] if b["kind"] == kind)


def _다_지은(kind, now=T0):
    """짓기 시작해서 다 지은 다음 열어 둔다"""
    assert village.build(1, kind, now)
    done = now + timedelta(minutes=village.BUILDINGS[kind]["minutes"])
    assert village.open_building(1, kind, done)
    return done


def test_처음_온_마을에는_꿀과_부탁_두_개가_있다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    state = village.state(1, now=T0)
    assert state["honey"] == village.START_HONEY
    assert [o["ready"] for o in state["orders"]] == [True, True]
    assert all(b["state"] == "empty" for b in state["buildings"])
    assert [v["id"] for v in state["villagers"]] == ["nahwa", "nawa"]
    hive, shop = _건물("hive"), _건물("shop")
    assert (hive["locked"], shop["locked"]) == (False, True)


def test_꿀벌집은_다_지어야_열리고_열면_경험치를_준다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    events = village.build(1, "hive", T0)
    assert events == [{"type": "built", "kind": "hive", "name": "꿀벌집", "spent": 15}]
    assert village.state(1, now=T0)["honey"] == village.START_HONEY - 15
    hive = _건물("hive")
    assert (hive["state"], hive["left"], hive["total"]) == ("building", 60, 60)
    assert village.open_building(1, "hive", later(0.5)) == []
    assert _건물("hive", later(1))["state"] == "ready"
    events = village.open_building(1, "hive", later(1))
    assert events[0] == {"type": "opened", "kind": "hive", "name": "꿀벌집", "level": 1}
    assert {"type": "exp", "amount": village.GAIN["open"]} in events
    assert _건물("hive", later(1))["state"] == "done"


def test_같은_건물을_두_번_짓거나_레벨_꿀이_모자라면_못_짓는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, honey=20)
    assert village.build(1, "shop", T0) == []          # 정원사 2레벨부터
    assert village.build(1, "hive", T0)
    assert village.build(1, "hive", T0) == []          # 이미 지음
    assert village.build(1, "nothing", T0) == []
    _새_마을(tmp_path, monkeypatch, level=2, honey=10)
    assert village.build(1, "house1", T0) == []        # 꿀 모자람


def test_꿀벌집은_시간마다_꿀을_모으고_다_차면_멈춘다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    opened = _다_지은("hive")
    honey = village.honey(1)
    hive = _건물("hive", opened + timedelta(minutes=45))
    assert (hive["hive"]["ready"], hive["hive"]["left"]) == (1, 15 * 60)
    events = village.collect(1, opened + timedelta(minutes=45))
    assert events[0] == {"type": "honey", "amount": village.HIVE_HONEY[0]}
    assert village.honey(1) == honey + village.HIVE_HONEY[0]
    # 남은 15분은 이어서 센다
    assert _건물("hive", opened + timedelta(minutes=60))["hive"]["ready"] == 1
    # 아주 오래 두어도 HIVE_CAP 번까지만 쌓인다
    full = _건물("hive", opened + timedelta(days=3))["hive"]
    assert (full["ready"], full["left"]) == (village.HIVE_CAP, 0)
    village.collect(1, opened + timedelta(days=3))
    assert _건물("hive", opened + timedelta(days=3))["hive"]["ready"] == 0
    assert village.collect(1, opened + timedelta(days=3)) == []


def test_꿀벌집_레벨을_올리면_한_번에_모으는_꿀이_는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, honey=500)
    opened = _다_지은("hive")
    events = village.upgrade(1, "hive", opened)
    assert events == [{"type": "upgrading", "kind": "hive", "name": "꿀벌집", "level": 2, "spent": 60}]
    assert _건물("hive", opened)["state"] == "upgrading"
    up = opened + timedelta(minutes=40)
    events = village.open_building(1, "hive", up)
    # 올리는 동안 모은 꿀(30분에 한 번)은 1레벨 값으로 먼저 받는다
    assert {"type": "honey", "amount": village.HIVE_HONEY[0]} in events
    hive = _건물("hive", up)
    assert (hive["level"], hive["hive"]["per"]) == (2, village.HIVE_HONEY[1])


def test_이웃_집을_다_지으면_이웃이_이사_오고_부탁_칸이_는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=2, honey=100)
    village.build(1, "house1", T0)
    events = village.open_building(1, "house1", later(20))
    assert {"type": "movein", "who": "ninan", "name": "니난몬"} in events
    assert {"type": "exp", "amount": village.GAIN["house"]} in events
    state = village.state(1, now=later(20))
    assert [v["id"] for v in state["villagers"]] == ["nahwa", "nawa", "ninan"]
    assert len(state["orders"]) == 3
    assert state["orders"][2]["who"] == "ninan"   # 운이 0.99 면 늘 마지막 이웃


def test_부탁은_창고에_있는_것으로_들어주고_잠시_뒤_새_부탁이_온다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    order = village.state(1, now=T0)["orders"][0]
    # 운이 0.99 면: 나와몬이, 지금 심을 수 있는 꽃 중 마지막(장미)을 한 송이
    assert (order["who"], order["wants"]) == ("nawa", [{"item": "rose", "name": "장미", "count": 1, "have": 0}])
    assert (order["honey"], order["exp"], order["can"]) == (round(38 * 1.5) + 4, 38 // 3 + 2, False)
    assert village.deliver(1, 0, T0) == []
    village.add_item(1, "rose", 1)
    honey = village.honey(1)
    events = village.deliver(1, 0, T0)
    assert events[0] == {"type": "order", "who": "nawa", "name": "나와몬", "honey": order["honey"], "exp": order["exp"]}
    assert village.honey(1) == honey + order["honey"]
    assert village.state(1, now=T0)["items"] == []
    waiting = village.state(1, now=T0)["orders"][0]
    assert (waiting["ready"], waiting["left"]) == (False, village.ORDER_NEXT * 60)
    assert village.state(1, now=later(village.ORDER_NEXT))["orders"][0]["ready"]
    assert next(q for q in garden_rpg.state(1, T0)["quests"] if q["id"] == "deliver")["done"] == 1


def test_부탁_덤_선물로_씨앗이나_영양제를_받는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    conn = __import__("db.storage", fromlist=["storage"]).connect()
    # 경험치는 0 으로 두어 레벨 업 보상이 섞이지 않게 한다
    conn.execute("UPDATE village_orders SET gift='seed', exp=0 WHERE user_id=1 AND slot=0")
    conn.execute("UPDATE village_orders SET gift='tonic', exp=0 WHERE user_id=1 AND slot=1")
    conn.commit()
    conn.close()
    village.add_item(1, "rose", 2)
    seeds, tonics = garden.seeds(1), garden_rpg.tonics(1)
    assert {"type": "gift", "item": "seed"} in village.deliver(1, 0, T0)
    assert {"type": "gift", "item": "tonic"} in village.deliver(1, 1, T0)
    assert (garden.seeds(1), garden_rpg.tonics(1)) == (seeds + 1, tonics + 1)


def test_부탁을_넘기면_조금_더_기다려야_새_부탁이_온다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    assert village.skip(1, 1, T0) == [{"type": "skip", "slot": 1}]
    assert village.skip(1, 1, T0) == []
    assert village.state(1, now=later(2))["orders"][1]["ready"] is False
    assert village.state(1, now=later(village.ORDER_SKIP))["orders"][1]["ready"] is True


def test_꾸미기를_놓으면_아늑함만큼_부탁_꿀이_는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    base = village.state(1, now=T0)["orders"][0]["honey"]
    events = village.place(1, 3, "lamp", T0)
    assert events[0] == {"type": "decor", "kind": "lamp", "name": "별빛 가로등", "spent": 12}
    state = village.state(1, now=T0)
    assert (state["decor"]["cozy"], state["decor"]["bonus"]) == (2, 2)
    assert state["decor"]["spots"][3] == {"spot": 3, "kind": "lamp", "name": "별빛 가로등"}
    assert state["orders"][0]["honey"] == base * 102 // 100
    assert village.place(1, 3, "pond", T0) == []        # 6레벨부터
    assert village.place(1, 99, "lamp", T0) == []       # 없는 자리
    assert village.clear(1, 3) == [{"type": "cleared", "spot": 3}]
    assert village.state(1, now=T0)["decor"]["cozy"] == 0


def test_아늑함_덤은_최대치까지만(tmp_path, monkeypatch):
    assert village.bonus(5) == 5
    assert village.bonus(80) == village.COZY_MAX


def test_공방은_꽃으로_만들고_다_되면_꺼낸다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=3, honey=500)
    opened = _다_지은("atelier")
    assert village.craft(1, "toner", opened) == []        # 데이지가 없음
    village.add_item(1, "daisy", 4)
    assert village.craft(1, "tint", opened) == []         # 공방 2레벨부터
    events = village.craft(1, "toner", opened)
    assert events == [{"type": "crafting", "recipe": "toner", "name": "데이지 토너"}]
    assert village.state(1, now=opened)["items"] == [{"item": "daisy", "name": "데이지", "count": 1, "sell": 2, "kind": "flower"}]
    atelier = _건물("atelier", opened)
    assert atelier["job"] == {"recipe": "toner", "name": "데이지 토너", "left": 15 * 60, "total": 15 * 60}
    assert village.craft(1, "toner", opened) == []        # 한 번에 하나만
    assert village.upgrade(1, "atelier", opened) == []    # 만드는 중에는 못 올린다
    assert village.take(1, opened + timedelta(minutes=14)) == []
    events = village.take(1, opened + timedelta(minutes=15))
    assert events[0] == {"type": "crafted", "recipe": "toner", "name": "데이지 토너"}
    assert {"type": "exp", "amount": 30 // 6} in events
    items = {i["item"]: i["count"] for i in village.state(1, now=opened)["items"]}
    assert items == {"daisy": 1, "toner": 1}


def test_공방_레벨이_오르면_더_빨리_만든다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=3, honey=500)
    opened = _다_지은("atelier")
    village.upgrade(1, "atelier", opened)
    up = opened + timedelta(minutes=30)
    village.open_building(1, "atelier", up)
    village.add_item(1, "tulip", 2)
    village.craft(1, "cream", up)
    assert _건물("atelier", up)["job"]["left"] == round(45 * village.ATELIER_SPEED[1] * 60)


def test_영양제로_짓기와_공방_일을_바로_끝낸다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=3, honey=500)
    tonics = garden_rpg.tonics(1)
    village.build(1, "atelier", T0)
    assert village.rush(1, "atelier", T0) == [{"type": "rush", "kind": "atelier", "name": "꽃 공방"}]
    assert garden_rpg.tonics(1) == tonics - 1
    assert _건물("atelier")["state"] == "ready"
    village.open_building(1, "atelier", T0)
    village.add_item(1, "daisy", 3)
    village.craft(1, "toner", T0)
    garden_rpg.give(1, tonics=1, now=T0)
    assert village.rush(1, "atelier", T0)
    assert village.take(1, T0)
    conn = __import__("db.storage", fromlist=["storage"]).connect()
    conn.execute("UPDATE garden_rpg SET tonics=0 WHERE user_id=1")
    conn.commit()
    conn.close()
    village.build(1, "hive", T0)
    assert village.rush(1, "hive", T0) == []              # 영양제가 없음


def test_씨앗_가게에서_꿀로_씨앗을_사고_남는_것을_판다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=2, honey=200)
    assert village.buy_seed(1, T0) == []                   # 가게가 아직 없음
    opened = _다_지은("shop")
    seeds, honey = garden.seeds(1), village.honey(1)
    assert village.buy_seed(1, opened) == [{"type": "bought", "item": "seed", "name": "씨앗", "spent": village.SEED_PRICE}]
    assert (garden.seeds(1), village.honey(1)) == (seeds + 1, honey - village.SEED_PRICE)
    for _ in range(village.SEED_DAILY - 1):
        assert village.buy_seed(1, opened)
    assert village.buy_seed(1, opened) == []               # 하루에 SEED_DAILY 개까지
    assert village.state(1, now=opened)["shop"]["seed_left"] == 0
    assert village.buy_seed(1, opened + timedelta(days=1))
    village.add_item(1, "tulip", 1)
    assert village.sell(1, "tulip", opened) == [{"type": "sold", "item": "tulip", "name": "튤립", "honey": 7}]
    assert village.sell(1, "tulip", opened) == []


def test_밭은_레벨과_꿀만큼_넓힐_수_있다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, honey=100)
    assert village.buy_plot(1, T0) == []                   # 7번째 칸은 2레벨부터
    garden_rpg.record(1, "pick", exp=EXP_FOR[2], now=T0)
    events = village.buy_plot(1, T0)
    assert events[0] == {"type": "bought", "item": "plot", "name": "밭 한 칸", "spent": 20}
    assert len(garden.load(1, T0)["plots"]) == garden.SLOTS + 1
    assert garden.plant(1, garden.SLOTS, "daisy", T0)
    nxt = village.state(1, now=T0)["plots"]
    assert (nxt["have"], nxt["next"]) == (7, {"cost": 35, "unlock": 3, "locked": True})


def test_분수와_온실은_정원을_돕는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=7, honey=1000)
    assert (village.pest_chance(1), village.luck(1)) == (None, 1.0)
    _다_지은("fountain")
    _다_지은("greenhouse")
    assert (village.pest_chance(1), village.luck(1)) == (village.FOUNTAIN_PEST, village.GREENHOUSE_LUCK)


def test_분수가_있으면_벌레가_덜_붙는다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch)
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.2)       # 기본 25% 면 붙고, 12% 면 안 붙는 운
    garden.plant(1, 0, "daisy", T0)
    garden.plant(1, 1, "daisy", T0)
    garden.water(1, 0, later(5))
    garden.water(1, 1, later(5), pest_chance=village.FOUNTAIN_PEST)
    plots = garden.load(1, later(5))["plots"]
    assert (plots[0]["pest"] > 0, plots[1]["pest"]) == (True, 0)


def test_온실이_있으면_희귀_꽃이_더_자주_핀다(tmp_path, monkeypatch):
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.1)       # 빛나는 꽃 끝(0.03+0.12=0.15) 안쪽
    assert garden_luck.rare() == ("shiny", 2)
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.2)
    assert garden_luck.rare() == ("", 1)
    assert garden_luck.rare(village.GREENHOUSE_LUCK) == ("shiny", 2)   # 0.045 + 0.18 = 0.225


def test_부탁은_공방을_지으면_만든_것도_달라고_한다(tmp_path, monkeypatch):
    _새_마을(tmp_path, monkeypatch, level=3, honey=500)
    _다_지은("atelier")
    monkeypatch.setattr(orders, "roll", lambda: 0.1)
    who, wants, honey, exp, gift = orders.new_order(3, {"atelier": _행("atelier")})
    # 운이 0.1 이면: 나화몬이, 두 줄 모두 공방에서 만든 것 중 첫 번째(데이지 토너)를 달라고 한다
    assert (who, wants, gift) == ("nahwa", {"toner": 2}, "seed")
    assert (honey, exp) == (round(60 * 1.5) + 4, 60 // 3 + 2)


def _행(kind):
    conn = __import__("db.storage", fromlist=["storage"]).connect()
    row = conn.execute("SELECT * FROM village_buildings WHERE user_id=1 AND kind=?", (kind,)).fetchone()
    conn.close()
    return row

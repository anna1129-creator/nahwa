"""마을의 값 표: 건물 · 꽃 값 · 공방 레시피 · 가게 가격 · 꾸미기 · 부탁 · 경험치. 숫자를 바꿀 때는 이 파일만 보면 된다"""
from game import garden

START_HONEY = 30

# 건물. 자리는 지도에 하나씩 정해져 있다
# cost: 짓는 값(꿀) / minutes: 짓는 시간 / level: 정원사 몇 레벨부터 / ups: 2레벨 · 3레벨로 올리는 (꿀, 분) / who: 이사 오는 이웃
BUILDINGS = {
    "hive": {"name": "꿀벌집", "cost": 15, "minutes": 1, "level": 1, "ups": ((60, 10), (150, 60)),
             "about": "꿀을 모아 줘요. 꿀이 차면 눌러서 가져가요"},
    "shop": {"name": "씨앗 가게", "cost": 30, "minutes": 5, "level": 2, "ups": (),
             "about": "꿀로 씨앗을 사고, 창고에 남는 것을 팔아요"},
    "atelier": {"name": "꽃 공방", "cost": 45, "minutes": 15, "level": 3, "ups": ((120, 30), (260, 120)),
                "about": "딴 꽃으로 토너 · 크림 · 틴트 · 향수를 만들어요"},
    "house1": {"name": "니난몬네 집", "cost": 40, "minutes": 20, "level": 2, "ups": (), "who": "ninan",
               "about": "니난몬이 이사 와요. 부탁 칸이 하나 늘어요"},
    "house2": {"name": "나나몬네 집", "cost": 70, "minutes": 60, "level": 4, "ups": (), "who": "nana",
               "about": "나나몬이 이사 와요. 부탁 칸이 하나 늘어요"},
    "house3": {"name": "쫀득이네 집", "cost": 110, "minutes": 120, "level": 6, "ups": (), "who": "jjon",
               "about": "쫀득이가 이사 와요. 부탁 칸이 하나 늘어요"},
    "house4": {"name": "꿀떡이네 집", "cost": 160, "minutes": 240, "level": 8, "ups": (), "who": "kkul",
               "about": "꿀떡이가 이사 와요. 부탁 칸이 하나 늘어요"},
    "fountain": {"name": "물방울 분수", "cost": 90, "minutes": 60, "level": 5, "ups": (),
                 "about": "물을 줄 때 벌레가 덜 붙어요"},
    "greenhouse": {"name": "유리 온실", "cost": 150, "minutes": 180, "level": 7, "ups": (),
                   "about": "빛나는 꽃 · 무지개 꽃이 더 자주 피어요"},
}
HIVE_EVERY = 30                  # 꿀벌집이 꿀을 한 번 모으는 데 걸리는 분
HIVE_HONEY = (4, 7, 10)          # 꿀벌집 레벨별로 한 번에 모으는 꿀
HIVE_CAP = 8                     # 꿀벌집에 쌓이는 최대 횟수. 다 차면 가져가야 다시 모은다
ATELIER_SPEED = (1.0, 0.8, 0.6)  # 공방 레벨별 만드는 시간 배수
FOUNTAIN_PEST = 0.12             # 분수가 있으면 물을 줄 때 벌레가 붙을 확률 (없으면 garden.PEST_CHANCE)
GREENHOUSE_LUCK = 1.5            # 온실이 있으면 희귀 꽃 확률에 곱하는 수

VILLAGERS = {"nahwa": "나화몬", "nawa": "나와몬", "ninan": "니난몬", "nana": "나나몬", "jjon": "쫀득이", "kkul": "꿀떡이"}

FLOWER_VALUE = {"daisy": 4, "tulip": 14, "sunflower": 24, "rose": 38}   # 꽃 한 송이 값 (팔 때 · 부탁 보상에 씀)
FLOWER_COUNT = {"daisy": (2, 4), "tulip": (1, 2), "sunflower": (1, 2), "rose": (1, 1)}  # 부탁 한 줄에 달라는 송이 수
RECIPES = {
    "toner": {"name": "데이지 토너", "needs": {"daisy": 3}, "minutes": 15, "value": 30, "atelier": 1},
    "cream": {"name": "튤립 크림", "needs": {"tulip": 2}, "minutes": 45, "value": 65, "atelier": 1},
    "oil": {"name": "해바라기 오일", "needs": {"sunflower": 2}, "minutes": 60, "value": 105, "atelier": 1},
    "tint": {"name": "장미 틴트", "needs": {"rose": 1, "daisy": 2}, "minutes": 90, "value": 120, "atelier": 2},
    "perfume": {"name": "꽃 향수", "needs": {"rose": 1, "tulip": 1, "sunflower": 1}, "minutes": 180, "value": 230, "atelier": 3},
}

PLOT_PRICES = ((20, 2), (35, 3), (55, 4), (80, 5), (110, 6), (150, 7))  # 밭 7 ~ 12번째 칸: (꿀, 정원사 레벨)
SEED_PRICE = 8     # 씨앗 가게에서 씨앗 하나 값
SEED_DAILY = 10    # 씨앗 가게에서 하루에 살 수 있는 씨앗 수

DECOR = {
    "fence": {"name": "꽃 울타리", "cost": 8, "cozy": 1, "level": 1},
    "lamp": {"name": "별빛 가로등", "cost": 12, "cozy": 2, "level": 1},
    "bench": {"name": "동글 벤치", "cost": 18, "cozy": 3, "level": 2},
    "tree": {"name": "솜사탕 나무", "cost": 22, "cozy": 3, "level": 2},
    "balloon": {"name": "풍선 꾸러미", "cost": 26, "cozy": 4, "level": 3},
    "swing": {"name": "나무 그네", "cost": 36, "cozy": 5, "level": 4},
    "arch": {"name": "꽃 아치", "cost": 45, "cozy": 6, "level": 5},
    "pond": {"name": "작은 연못", "cost": 60, "cozy": 8, "level": 6},
}
SPOTS = 10        # 꾸미기 자리 수
COZY_MAX = 30     # 아늑함 1 마다 부탁 꿀 +1%, 최대 30%

ORDER_BASE = 2    # 처음 부탁 칸 (나화몬 · 나와몬). 이웃이 이사 올 때마다 한 칸씩 는다
ORDER_NEXT = 1    # 부탁을 들어주면 그 칸에 다음 부탁이 오기까지 분
ORDER_SKIP = 3    # 다른 부탁으로 바꾸면 다음 부탁이 오기까지 분
GIFT_SEED = 0.2   # 부탁 보상에 씨앗이 덤으로 붙을 확률
GIFT_TONIC = 0.08 # 부탁 보상에 영양제가 덤으로 붙을 확률

GAIN = {"open": 10, "house": 15, "upgrade": 15, "decor": 3, "plot": 5}  # 마을 일을 하면 받는 경험치


def item_name(item):
    """창고 물건 이름 (꽃이면 꽃 이름, 공방에서 만든 것이면 그 이름)"""
    if item in garden.KINDS:
        return garden.KINDS[item][0]
    if item in RECIPES:
        return RECIPES[item]["name"]
    return item


def item_value(item):
    """창고 물건 하나의 값 (꿀)"""
    if item in FLOWER_VALUE:
        return FLOWER_VALUE[item]
    if item in RECIPES:
        return RECIPES[item]["value"]
    return 0


def sell_price(item):
    """씨앗 가게에 팔면 받는 꿀 (값의 절반, 적어도 1)"""
    return max(1, item_value(item) // 2)

"""
나화 마을: 정원 둘레에 집과 가게를 짓고, 이웃 나화몬들의 부탁을 들어주는 마을 짓기
밭(심기 · 물 · 뽑기 · 벌레)은 game/garden.py, 레벨 · 퀘스트 · 영양제는 game/garden_rpg.py 가 맡는다.
시간은 전부 서버 시각으로 잰다

파일마다 맡은 일
  rules.py      값 표 (건물 · 꽃 값 · 레시피 · 가게 가격 · 꾸미기 · 부탁 · 경험치)
  tables.py     표 만들기, 꿀 · 창고 · 건물 줄 읽고 쓰기, 시간 글자
  buildings.py  짓기 · 레벨 올리기 · 열기 · 바로 끝내기 · 꿀벌집 · 분수와 온실 효과
  atelier.py    꽃 공방
  orders.py     이웃 부탁
  shop.py       씨앗 가게 · 밭 넓히기
  decor.py      꾸미기 · 아늑함
  state.py      마을 화면에 줄 것 전부

바깥(서버 주소 · 테스트)에서는 from game import village 하나로 아래 이름들을 쓴다
"""
from game.village.atelier import craft, take
from game.village.buildings import build, collect, luck, open_building, pest_chance, rush, upgrade
from game.village.tables import add_item, honey
from game.village.decor import bonus, clear, place
from game.village.orders import deliver, skip
from game.village.rules import (
    ATELIER_SPEED, BUILDINGS, COZY_MAX, DECOR, FOUNTAIN_PEST, GAIN, GREENHOUSE_LUCK, HIVE_CAP, HIVE_EVERY, HIVE_HONEY,
    ORDER_NEXT, ORDER_SKIP, PLOT_PRICES, RECIPES, SEED_DAILY, SEED_PRICE, SPOTS, START_HONEY, VILLAGERS,
    item_name, item_value, sell_price,
)
from game.village.shop import buy_plot, buy_seed, sell
from game.village.state import state

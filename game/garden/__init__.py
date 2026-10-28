"""
나화몬 정원 (작은 게임)
씨앗 심기 → 1단계 기다리기 → 물 주기 → 2단계 기다리기 → 물 주기 → 3단계 기다리기 → 다 핀 꽃을 뽑아 꽃다발 통에 넣으면 점수
시간은 전부 서버 시각으로 잰다 (폰 시계를 바꿔도 빨리 자라지 않게)

파일마다 맡은 일
  rules.py    값 표 (밭 칸 · 씨앗 · 꽃 종류 · 벌레 · 희귀 꽃 · 쿠폰)
  timing.py   자라는 단계 · 남은 시간 글자
  tables.py   표 만들기, 여러 파일이 같이 쓰는 줄 읽기
  luck.py     운 (벌레가 붙는지, 희귀 꽃이 나오는지)
  plots.py    밭: 화면에 줄 것 · 심기 · 물 · 벌레 · 영양제 · 뽑기 · 밭 넓히기
  seedbag.py  씨앗 보기 · 더하기
  exchange.py 점수 · 뽑기 쿠폰 · 테스트 티켓
  records.py  꽃다발 통 · 도감

바깥(서버 주소 · 마을 · 테스트)에서는 from game import garden 하나로 아래 이름들을 쓴다
"""
from game.garden.exchange import (
    can_make, coupon_count, coupons, extra_today, make_coupon, make_ticket, points, score, tickets_made, use_coupon,
)
from game.garden.records import dex, pick_log, picks
from game.garden.plots import add_slot, harvest, load, pick, plant, shoo, tonic, water
from game.garden.rules import (
    COUPON_EVERY, DAILY_SEEDS, FMT, KINDS, MAX_SLOTS, PEST_CHANCE, PEST_HP, RARE_NAMES, RARES, SLOTS, START_SEEDS,
)
from game.garden.seedbag import add_seeds, seeds
from game.garden.tables import slot_count
from game.garden.timing import clock, stage, wait_text

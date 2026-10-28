"""정원의 운: 벌레가 붙는지, 희귀 꽃이 나오는지. 테스트에서는 roll 을 정해 둔 값으로 바꿔 끼운다"""
import random

from game.garden.rules import RARES

roll = random.random  # 0 이상 1 미만의 운


def rare(luck=1.0):
    """뽑을 때 운을 굴려 (희귀 이름, 점수 배수)를 돌려준다. 보통 꽃이면 ("", 1). luck 은 희귀 꽃이 나올 확률에 곱하는 수 (마을의 유리 온실)"""
    dice = roll()
    edge = 0
    for name, chance, times in RARES:
        edge += chance * luck
        if dice < edge:
            return name, times
    return "", 1

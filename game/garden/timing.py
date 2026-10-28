"""꽃이 자라는 단계와 남은 시간, 기다리는 시간을 글자로"""
from datetime import timedelta
import math

from game.garden.rules import KINDS


def stage(kind, planted_at, watered_at, watered2_at, now):
    """지금 단계와 다음 단계까지 남은 초를 돌려준다.
    seed: 1단계를 기다리는 씨앗 / water: 첫 물을 줄 수 있음
    sprout: 2단계를 기다리는 새싹 / water2: 두 번째 물을 줄 수 있음
    bud: 3단계를 기다리는 꽃봉오리 / bloom: 다 핌"""
    waits = KINDS[kind][1]
    if watered_at is None:
        start, minutes, waiting, done = planted_at, waits[0], "seed", "water"
    elif watered2_at is None:
        start, minutes, waiting, done = watered_at, waits[1], "sprout", "water2"
    else:
        start, minutes, waiting, done = watered2_at, waits[2], "bud", "bloom"
    left = (start + timedelta(minutes=minutes) - now).total_seconds()
    if left > 0:
        return (waiting, math.ceil(left))
    return (done, 0)


def clock(seconds):
    """남은 초를 3:12, 1:02:05, 2일 5시간 처럼 보여 준다"""
    d, rest = divmod(seconds, 86400)
    h, rest = divmod(rest, 3600)
    m, s = divmod(rest, 60)
    if d:
        if h:
            return f"{d}일 {h}시간"
        return f"{d}일"
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def wait_text(minutes):
    """기다리는 분을 5분, 6시간, 하루, 3일 처럼 짧게 적는다"""
    if minutes < 60:
        return f"{minutes}분"
    if minutes < 1440:
        return f"{minutes // 60}시간"
    if minutes == 1440:
        return "하루"
    return f"{minutes // 1440}일"

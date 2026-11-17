import pytest

from ai import ingredient_roles
from game import garden_rpg
from game.garden import luck as garden_luck
from game.village import orders as village_orders


@pytest.fixture(autouse=True)
def 운은_늘_같게(monkeypatch):
    """정원의 운(벌레 · 희귀 꽃 · 떨어지는 영양제 · 마을 부탁)을 테스트마다 같게: 아무 일도 안 일어나는 쪽"""
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.99)
    monkeypatch.setattr(garden_rpg, "roll", lambda: 0.99)
    monkeypatch.setattr(village_orders, "roll", lambda: 0.99)


@pytest.fixture(autouse=True)
def 성분_분류는_진짜_Gemini_를_부르지_않음(monkeypatch):
    """전성분을 저장 · 보면 뒤에서 분류를 묻는다. 시험에서는 아무것도 분류하지 않는 가짜로 (무료 한도를 쓰지 않게)"""
    async def 가짜_분류(names):
        return {}, "fake"

    monkeypatch.setattr(ingredient_roles, "classify", 가짜_분류)

import pytest

from game import garden_rpg
from game.garden import luck as garden_luck
from game.village import orders as village_orders


@pytest.fixture(autouse=True)
def 운은_늘_같게(monkeypatch):
    """정원의 운(벌레 · 희귀 꽃 · 떨어지는 영양제 · 마을 부탁)을 테스트마다 같게: 아무 일도 안 일어나는 쪽"""
    monkeypatch.setattr(garden_luck, "roll", lambda: 0.99)
    monkeypatch.setattr(garden_rpg, "roll", lambda: 0.99)
    monkeypatch.setattr(village_orders, "roll", lambda: 0.99)

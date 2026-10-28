"""씨앗: 가진 수 보기 · 더하기 (하루 선물은 plots.load 가 준다)"""
from game.garden import tables
from game.garden.plots import load
from game.garden.rules import START_SEEDS


def seeds(user_id):
    """지금 가진 씨앗 수만 본다. load 와 달리 씨앗을 주지 않는다 (모든 화면의 머리글에서 씀).
    정원에 한 번도 안 온 사람은 처음 오면 받을 씨앗 수를 보여 준다."""
    conn = tables.connect()
    row = conn.execute("SELECT seeds FROM garden_stats WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    if row is None:
        return START_SEEDS
    return row["seeds"]


def add_seeds(user_id, count, now=None):
    """씨앗을 더한다 (마을 씨앗 가게 · 부탁 선물). 정원에 처음 온 사람이면 정원부터 만든다"""
    load(user_id, now)
    conn = tables.connect()
    conn.execute("UPDATE garden_stats SET seeds = seeds + ? WHERE user_id=?", (count, user_id))
    conn.commit()
    conn.close()

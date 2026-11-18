import sqlite3
from datetime import date

from ai.agent import queries
from db import schema

TODAY = date(2026, 11, 18)


def make_db():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    schema.migrate(conn)
    rows = [
        (1, "라운드랩", "독도 토너", "토너·스킨", "2026-11-20"),
        (1, "라운드랩", "자작나무 크림", "크림·로션", "2027-03-01"),
        (1, "에스트라", "아토베리어 크림", "크림·로션", "2026-11-10"),
        (1, "100%퓨어", "선크림", "선케어", "2027-01-01"),
        (2, "라운드랩", "독도 로션", "크림·로션", "2026-11-19"),
    ]
    conn.executemany("INSERT INTO cosmetics (user_id, brand, name, category, pao_expiry, open_date, pao_month) VALUES (?, ?, ?, ?, ?, '2026-05-01', 6)", rows)
    return conn


def 이름들(result):
    return [item["name"] for item in result["items"]]


def test_브랜드_일부로_찾고_급한_순서_내_것만():
    assert 이름들(queries.search(make_db(), 1, TODAY, {"brand": "라운드"})) == ["독도 토너", "자작나무 크림"]


def test_종류와_남은_날을_같이_걸면_둘_다_맞는_것만():
    result = queries.search(make_db(), 1, TODAY, {"category": "크림·로션", "max_days_left": 30})
    assert 이름들(result) == ["아토베리어 크림"]
    assert result["items"][0]["days_left"] == -8


def test_조건이_없으면_전부():
    assert queries.search(make_db(), 1, TODAY, {})["count"] == 4


def test_퍼센트를_와일드카드로_읽지_않음():
    assert 이름들(queries.search(make_db(), 1, TODAY, {"brand": "100%"})) == ["선크림"]
    assert queries.search(make_db(), 1, TODAY, {"brand": "%"})["count"] == 1


def test_이름_칸에_브랜드를_섞어_넣어도_낱말마다_찾음():
    """11/18 채점표 빼기-07: 모델이 name 에 '에스트라 크림'을 넣어서 '아토베리어 크림'을 못 찾았음"""
    assert 이름들(queries.search(make_db(), 1, TODAY, {"name": "에스트라 크림"})) == ["아토베리어 크림"]
    assert 이름들(queries.search(make_db(), 1, TODAY, {"name": "라운드랩 독도 토너"})) == ["독도 토너"]
    assert 이름들(queries.search(make_db(), 1, TODAY, {"name": "독도  토너"})) == ["독도 토너"]
    assert queries.search(make_db(), 1, TODAY, {"name": "에스트라 토너"})["count"] == 0

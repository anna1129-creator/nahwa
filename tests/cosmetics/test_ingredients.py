import sqlite3

from cosmetics import ingredients
from db import schema


def make_db():
    conn = sqlite3.connect(":memory:")
    schema.migrate(conn)
    return conn


def test_붙여_넣은_전성분을_나눔_숫자_사이_쉼표는_이름():
    text = "[전성분] 정제수, 글리세린, 1,2-헥산다이올,  나이아신아마이드.\n판테놀；글리세린"
    assert ingredients.parse(text) == ["정제수", "글리세린", "1,2-헥산다이올", "나이아신아마이드", "판테놀"]


def test_영어_라벨과_전각_쉼표도_읽음():
    assert ingredients.parse("Ingredients: Water， Glycerin, water") == ["Water", "Glycerin"]


def test_저장하면_순서대로_읽히고_다시_저장하면_통째로_바뀜():
    conn = make_db()
    assert ingredients.save(conn, 1, 7, ["정제수", "글리세린", "판테놀"]) == ["정제수", "글리세린", "판테놀"]
    assert ingredients.load(conn, 1, 7) == ["정제수", "글리세린", "판테놀"]
    ingredients.save(conn, 1, 7, ["정제수", "병풀추출물"])
    assert ingredients.load(conn, 1, 7) == ["정제수", "병풀추출물"]
    assert ingredients.load(conn, 2, 7) == []


def test_같은_성분은_이름_표에_한_번만():
    conn = make_db()
    ingredients.save(conn, 1, 7, ["정제수", "글리세린"])
    ingredients.save(conn, 1, 8, ["글리세린", "정제수"])
    assert conn.execute("SELECT COUNT(*) FROM ingredients").fetchone()[0] == 2

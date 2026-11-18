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


def 뺀_제품(conn, user_id, cosmetic_id, reason, names):
    ingredients.save(conn, user_id, cosmetic_id, names)
    conn.execute("INSERT INTO deleted (reason, created_at, user_id, cosmetic_id) VALUES (?, '2026-11-18', ?, ?)",
                 (reason, user_id, cosmetic_id))
    conn.commit()


def test_안_맞은_제품에_더_자주_있던_성분만_두_번_이상():
    conn = make_db()
    뺀_제품(conn, 1, 1, "not_suitable", ["정제수", "향료", "리모넨"])
    뺀_제품(conn, 1, 2, "not_suitable", ["정제수", "향료"])
    뺀_제품(conn, 1, 3, "not_suitable", ["정제수", "알코올"])
    뺀_제품(conn, 1, 4, "used_up", ["정제수", "글리세린"])
    뺀_제품(conn, 1, 5, "used_up", ["정제수", "글리세린", "향료"])
    뺀_제품(conn, 1, 6, "mistake", ["향료"])
    conn.execute("INSERT INTO deleted (reason, created_at, user_id, cosmetic_id) VALUES ('not_suitable', '2026-11-18', 1, 99)")
    result = ingredients.suspects(conn, 1)
    assert (result["bad_total"], result["good_total"]) == (3, 2)
    assert result["items"] == [{"name": "향료", "bad": 2, "good": 1, "gap": 0.17, "role": None}]


def test_다른_사람_기록은_섞이지_않음():
    conn = make_db()
    뺀_제품(conn, 1, 1, "not_suitable", ["향료"])
    뺀_제품(conn, 2, 2, "not_suitable", ["향료"])
    뺀_제품(conn, 2, 3, "not_suitable", ["향료"])
    assert ingredients.suspects(conn, 1)["items"] == []
    assert ingredients.suspects(conn, 2)["items"][0]["name"] == "향료"


def test_기록이_없으면_빈_결과():
    assert ingredients.suspects(make_db(), 1) == {"bad_total": 0, "good_total": 0, "min_bad": 2, "items": []}


def 화장대(conn):
    conn.execute("INSERT INTO cosmetics (id, brand, name, open_date, pao_month, pao_expiry, user_id) VALUES "
                 "(1, '라운드랩', '독도 토너', '2026-05-01', 12, '2027-05-01', 1), "
                 "(2, '에스트라', '아토베리어 크림', '2026-09-01', 12, '2027-09-01', 1), "
                 "(3, '아이소이', '세럼', '2026-10-01', 6, '2027-04-01', 1)")
    ingredients.save(conn, 1, 1, ["정제수", "향료", "알코올"])
    ingredients.save(conn, 1, 2, ["정제수", "세라마이드엔피", "합성향료"])


def test_전성분_보기는_내_화장대_것만():
    conn = make_db()
    화장대(conn)
    assert ingredients.of_cosmetic(conn, 1, 1) == {"brand": "라운드랩", "name": "독도 토너", "saved": True,
                                                   "ingredients": ["정제수", "향료", "알코올"], "roles": {}}
    assert ingredients.of_cosmetic(conn, 1, 3)["saved"] is False
    assert "error" in ingredients.of_cosmetic(conn, 2, 1)
    assert "error" in ingredients.of_cosmetic(conn, 1, "1")


def test_성분으로_찾으면_들어_있는_화장품과_전성분_없는_화장품_수():
    conn = make_db()
    화장대(conn)
    result = ingredients.find(conn, 1, "향료")
    assert [(item["name"], item["matched"]) for item in result["items"]] == [("독도 토너", ["향료"]), ("아토베리어 크림", ["합성향료"])]
    assert result["without_ingredient_list"] == 1
    assert ingredients.find(conn, 1, "%")["count"] == 0
    assert "error" in ingredients.find(conn, 1, "  ")


def test_새_전성분에서_예전에_안_맞았던_성분을_골라_냄():
    conn = make_db()
    뺀_제품(conn, 1, 1, "not_suitable", ["정제수", "향료"])
    뺀_제품(conn, 1, 2, "not_suitable", ["향료", "리모넨"])
    assert ingredients.flagged(conn, 1, ["정제수", "판테놀", "향료"]) == ["향료"]
    assert ingredients.flagged(conn, 2, ["향료"]) == []
    assert ingredients.flagged(conn, 1, []) == []


def 분류해_둠(conn, roles):
    conn.executemany("UPDATE ingredients SET role = ? WHERE name = ?", [(role, name) for name, role in roles.items()])
    conn.commit()


def test_정한_성분과_아직_물을_성분을_나눔():
    conn = make_db()
    ingredients.save(conn, 1, 7, ["정제수", "글리세린", "향료"])
    분류해_둠(conn, {"글리세린": "보습"})
    assert ingredients.to_ask(conn, 1, ["향료", "정제수", "글리세린", "없는성분"], "2026-11-18 09:00:00") == ["향료", "정제수"]
    assert ingredients.roles_of(conn, 1, ["정제수", "글리세린"]) == {"글리세린": "보습"}
    assert ingredients.to_ask(conn, 1, [], "2026-11-18") == [] and ingredients.roles_of(conn, 1, []) == {}


def test_내_짐작은_내_화면_나화몬_도구에서만_보임():
    conn = make_db()
    화장대(conn)
    conn.execute("UPDATE ingredients SET guess = '향', guess_from = 1 WHERE name = '향료'")
    assert ingredients.of_cosmetic(conn, 1, 1)["roles"] == {"향료": "향"}
    assert [item["name"] for item in ingredients.find(conn, 1, role="향")["items"]] == ["독도 토너"]
    assert ingredients.roles_of(conn, 2, ["향료"]) == {}


def test_하는_일로_찾고_아직_분류_안_된_성분_수도_알려_줌():
    conn = make_db()
    화장대(conn)
    분류해_둠(conn, {"정제수": "용제·베이스", "세라마이드엔피": "보습", "향료": "향", "합성향료": "향"})
    result = ingredients.find(conn, 1, role="보습")
    assert [(item["name"], item["matched"]) for item in result["items"]] == [("아토베리어 크림", ["세라마이드엔피"])]
    assert result["roles"] == {"세라마이드엔피": "보습"}
    assert result["not_classified_yet"] == 1
    both = ingredients.find(conn, 1, "향료", "향")
    assert [item["name"] for item in both["items"]] == ["독도 토너", "아토베리어 크림"]
    assert "not_classified_yet" not in ingredients.find(conn, 1, "향료")
    assert "error" in ingredients.find(conn, 1, role="마법")


def test_전성분_보기에_분류도_같이():
    conn = make_db()
    화장대(conn)
    분류해_둠(conn, {"향료": "향"})
    assert ingredients.of_cosmetic(conn, 1, 1)["roles"] == {"향료": "향"}

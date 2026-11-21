import sqlite3
from datetime import date
from ai import tools

def make_db():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cosmetics (id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, name TEXT NOT NULL, open_date TEXT NOT NULL, pao_month INTEGER NOT NULL, pao_expiry TEXT, category TEXT, user_id INTEGER, pao_guessed INTEGER DEFAULT 0)")
    conn.execute("CREATE TABLE deleted (id INTEGER PRIMARY KEY AUTOINCREMENT, reason TEXT NOT NULL, days_open INTEGER, pao_month INTEGER, brand TEXT, name TEXT, created_at TEXT NOT NULL, user_id INTEGER, category TEXT)")
    conn.row_factory = sqlite3.Row
    return conn


def test_화장품넣기():
    conn = make_db()
    conn.execute("""INSERT INTO cosmetics
                VALUES (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너',1,0)
    """)
    rows = conn.execute("SELECT * FROM cosmetics").fetchall()
    assert len(rows) ==1
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert result == [{"id":1,"brand":'나화',"name":'토너',"category":'토너',"pao_expiry":'2026-10-20',"days_left":10}]

def test_화장품넣기2():
    conn = make_db()
    conn.execute("""INSERT INTO cosmetics
                    VALUES (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너',1,0)
        """)
    conn.execute("""INSERT INTO cosmetics
                VALUES (2, '나화', '크림', '2026-04-20', 6, '2026-10-20', '토너', 2,0)
    """)
    conn.execute("SELECT * FROM cosmetics").fetchall()
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert len(result) == 1
    assert result[0]["name"]=='토너'


def test_화장품없으면():
    conn = make_db()
    rows = conn.execute("SELECT * FROM cosmetics").fetchall()
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert result == []

def test_급한순서():
    conn = make_db()
    rows = conn.execute("""INSERT INTO cosmetics VALUES
            (1, '나화', '토너', '2026-04-20', 6, '2026-10-20', '토너', 1,0),
            (2, '나화', '크림', '2026-04-07', 6, '2026-10-07', '크림', 1,0),
            (3, '나화', '쿠션', '2026-05-19', 6, '2026-11-19', '쿠션', 1,0)
    """)
    result = tools.my_cosmetic_list(conn, 1, date(2026, 10, 10))
    assert len(result) == 3
    assert result[0]["name"] == "크림"
    assert result[1]["name"] == "토너"
    assert result[2]["name"] == "쿠션"

def test_실수없을때():
    conn = make_db()
    result = tools.count_mistakes(conn,1)
    assert result == 0

def test_실수한번():
    conn = make_db()
    rows = conn.execute("""
            INSERT INTO deleted VALUES
            (1,'mistake',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너')
            """)
    result = tools.count_mistakes(conn,1)
    assert result == 1

def test_실수만세기():
    conn = make_db()
    rows = conn.execute("""
            INSERT INTO deleted VALUES
            (1,'mistake',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
            (2,'mistake',3,6,'나화','크림','2026-10-10 12:00:00',2,'크림'),
            (3,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너')
            """)
    result = tools.count_mistakes(conn,1)
    assert result == 1

def test_이유없으면():
    conn = make_db()
    row = tools.count_deleted(conn,1)
    assert row == 0

def test_이유있으면():
    conn = make_db()
    rows = conn.execute("""
                INSERT INTO deleted VALUES
                (1,'expired',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
                (2,'expired',3,6,'나화','크림','2026-10-10 12:00:00',2,'크림'),
                (3,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너')
                """)
    result = tools.count_by_reason(conn,1,'expired')
    assert result == 1

def test_실수빼고세기():
    conn = make_db()
    rows = conn.execute("""
            INSERT INTO deleted VALUES
            (1,'mistake',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
            (2,'mistake',3,6,'나화','크림','2026-10-10 12:00:00',2,'크림'),
            (3,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너')
            """)
    result = tools.count_deleted(conn,1)
    assert result == 1

def test_요약():
    conn = make_db()
    rows = conn.execute("""
            INSERT INTO deleted VALUES
            (1,'mistake',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
            (2,'mistake',3,6,'나화','크림','2026-10-10 12:00:00',2,'크림'),
            (3,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너')
            """)
    result = tools.my_deleted_summary(conn,1)
    assert result["total"] == 1
    assert result["mistakes"] == 1
    assert result["by_reason"] == {"used_up":1, "expired":0, "not_suitable":0}
    assert result["by_category"] == [{"category": "토너", "count":1}]
def test_종류없으면():
    conn= make_db()
    result = tools.count_by_category(conn,1)
    assert result == []

def test_종류별세기():
    conn = make_db()
    rows = conn.execute("""
                INSERT INTO deleted VALUES
                (1,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
                (2,'expired',3,6,'나화','토너','2026-10-10 12:00:00',1,'토너'),
                (3,'used_up',3,6,'나화','크림','2026-10-10 12:00:00',1,'크림'),
                (4,'mistake',3,6,'나화','쿠션','2026-10-10 12:00:00',1,'쿠션'),
                (5,'used_up',3,6,'나화','크림','2026-10-10 12:00:00',2,'크림')
                """)
    result = tools.count_by_category(conn,1)
    assert result == [{"category": "토너", "count": 2}, {"category": "크림", "count": 1}]

def test_종류미정():
    conn = make_db()
    rows = conn.execute("""
            INSERT INTO deleted VALUES
           (1,'used_up',3,6,'나화','토너','2026-10-10 12:00:00',1,NULL),
            (2,'expired',3,6,'나화','토너','2026-10-10 12:00:00',1,NULL),
            (3,'used_up',3,6,'나화','크림','2026-10-10 12:00:00',1,'쿠션')
            """)
    result = tools.count_by_category(conn,1)
    assert result == [{"category": "미정", "count": 2}, {"category": "쿠션", "count": 1}]

def test_등록하면_목록에():
    conn = make_db()
    rows = tools.insert_cos(conn,1,date(2026,10,10),'나화','틴트',3, open_date='2026-10-10')
    result = tools.my_cosmetic_list(conn,1,date(2026,10,10))
    assert len(result) == 1
    assert result[0]["name"] == '틴트'
    assert rows == {"id": 1,"open_date":'2026-10-10', "pao_expiry": '2027-01-10',"pao_month":3}
    row = conn.execute("SELECT pao_guessed FROM cosmetics").fetchone()
    assert row[0] == 0

def test_어제등록():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','틴트',3, days_ago=1)
    assert result == {"id": 1, "open_date": '2026-10-09',"pao_expiry": '2027-01-09',"pao_month" : 3}

def test_날짜틀리게등록():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','틴트',3,open_date='어제')
    assert "error" in result
    items = tools.my_cosmetic_list(conn,1,date(2026,10,10))
    assert items == []

def test_기간틀리게등록():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','틴트',-3,days_ago=1)
    assert "error" in result
    items = tools.my_cosmetic_list(conn,1,date(2026,10,10))
    assert items == []

def test_종류등록():
    conn = make_db()
    item = tools.insert_cos(conn,1,date(2026,10,10),'나화','틴트',3,days_ago=1,category='토너·스킨')
    items = tools.my_cosmetic_list(conn,1,date(2026,10,10))
    assert items[0]["category"] == '토너·스킨'

def test_기간없이등록():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','토너',open_date='2026-10-10', category = '토너·스킨')
    assert result["pao_expiry"] == '2027-04-10'
    assert result["pao_month"] == 6
    row = conn.execute("SELECT pao_guessed FROM cosmetics").fetchone()
    assert row[0] == 1


def test_기간종류없이등록():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','토너',open_date='2026-10-10')
    assert "error" in result
    items = tools.my_cosmetic_list(conn,1,date(2026,10,10))
    assert items == []

def test_삭제후_목록확인():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','토너',open_date='2026-10-10', category = '토너·스킨')
    delete = tools.delete_cos(conn,1,date(2026,10,11),1,'used_up')
    items = tools.my_cosmetic_list(conn,1,date(2026,10,11))
    assert items == []

def test_삭제후_기록확인():
    conn = make_db()
    result = tools.insert_cos(conn,1,date(2026,10,10),'나화','토너',open_date='2026-10-10', category = '토너·스킨')
    delete = tools.delete_cos(conn,1,date(2026,10,11),1,'used_up')
    summary = tools.my_deleted_summary(conn,1)
    assert summary["total"] == 1
    assert summary["by_category"] == [{"category": "토너·스킨", "count": 1}]
    row = conn.execute("SELECT days_open FROM deleted").fetchone()
    assert row[0] == 1

def test_없는번호삭제():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',open_date='2026-10-10', category = '토너·스킨')
    delete = tools.delete_cos(conn,1,date(2026,10,12),99,'used_up')
    assert "error" in delete
    items = tools.my_cosmetic_list(conn,1,date(2026,10,12))
    assert len(items) ==1

def test_이유틀리게삭제():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',open_date='2026-10-10', category = '토너·스킨')
    delete = tools.delete_cos(conn,1,date(2026,10,13),1,'버림')
    assert "error" in delete
    items = tools.my_cosmetic_list(conn,1,date(2026,10,12))
    assert len(items) ==1

def test_삭제후기록확인():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',open_date='2026-10-12', category = '토너·스킨')
    delete = tools.delete_cos(conn,1,date(2026,10,13),1,'mistake')
    assert delete["days_open"] ==1

def test_이름고치기():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',open_date='2026-10-16', category = '토너·스킨')
    update = tools.update_cos(conn,1,1,'name','로션')
    assert update["name"] == '로션'

def test_개봉일고치면_마지막날도():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',pao_month=6,open_date='2026-10-01')
    update = tools.update_cos(conn,1,1,'open_date','2026-09-01')
    assert update["pao_expiry"] == '2027-03-01'
    assert update["before"]["pao_expiry"] == '2027-04-01'

def test_사용기간고치면_예상표시지움():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',open_date='2026-10-01',category='토너·스킨')
    update = tools.update_cos(conn,1,1,'pao_month',12)
    row = conn.execute("SELECT pao_guessed FROM cosmetics WHERE id=1").fetchone()
    assert update["pao_expiry"] == '2027-10-01'
    assert row["pao_guessed"] == 0

def test_예상한사용기간은_종류따라():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','섀도',open_date='2026-10-01',category='토너·스킨')
    update = tools.update_cos(conn,1,1,'category','섀도우')
    assert update["pao_month"] == 12
    assert update["pao_expiry"] == '2027-10-01'

def test_직접적은사용기간은_종류바꿔도그대로():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','섀도',pao_month=24,open_date='2026-10-01',category='토너·스킨')
    update = tools.update_cos(conn,1,1,'category','섀도우')
    assert update["pao_month"] == 24

def test_없는번호고치기():
    conn = make_db()
    update = tools.update_cos(conn,1,99,'name','로션')
    assert "error" in update

def test_남의화장품은못고침():
    conn = make_db()
    tools.insert_cos(conn,2,date(2026,10,12),'나화','토너',pao_month=6,open_date='2026-10-01')
    update = tools.update_cos(conn,1,1,'name','로션')
    row = conn.execute("SELECT name FROM cosmetics WHERE id=1").fetchone()
    assert "error" in update
    assert row["name"] == '토너'

def test_고칠수없는칸():
    conn = make_db()
    tools.insert_cos(conn,1,date(2026,10,12),'나화','토너',pao_month=6,open_date='2026-10-01')
    assert "error" in tools.update_cos(conn,1,1,'user_id',2)
    assert "error" in tools.update_cos(conn,1,1,'pao_expiry','2030-01-01')
    assert "error" in tools.update_cos(conn,1,1,'pao_month',0)
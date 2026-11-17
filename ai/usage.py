from datetime import datetime, date
import os
import sqlite3
from db.sql import prefix_range
from db.storage import connect
from dotenv import load_dotenv

load_dotenv()
PRICE_IN = float(os.getenv("PRICE_INPUT_PER_1M_KRW",0))
PRICE_OUT = float(os.getenv("PRICE_OUTPUT_PER_1M_KRW",0))
BUDGET = float(os.getenv("MONTHLY_BUDGET_KRW", 0))

def total_cost(records):
    cost_i = 0
    cost_o = 0
    for r in records:
        cost_i += r["input_tokens"]
        cost_o += r["output_tokens"]
    cost_i = cost_i / 1000000 * PRICE_IN
    cost_o = cost_o / 1000000 * PRICE_OUT
    return cost_i+cost_o

def cost_since(prefix):
    conn = connect()
    row = conn.execute(
        "SELECT COALESCE(SUM(input_tokens), 0) AS input_tokens, COALESCE(SUM(output_tokens), 0) AS output_tokens "
        "FROM usage WHERE created_at >= ? AND created_at < ?", prefix_range(prefix)).fetchone()
    conn.close()
    return total_cost([row])

def today_cost():
    return cost_since(str(date.today()))


def month_cost():
    return cost_since(str(date.today())[:7])

def over_budget(budget=BUDGET):
    if budget <= 0:
        return False 
    else:
        return month_cost() > budget

def add_usage(model, input_tokens, output_tokens, result):
    conn = connect()
    conn.execute(
        "INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) "
        "VALUES (?,?,?,?,?)",
        (model, input_tokens, output_tokens, result,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def add_usages(rows):
    """(모델, 입력 토큰, 출력 토큰, 결과) 여러 줄을 commit 한 번으로 (ai/usage_writer.py 의 일꾼이 부른다)"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = connect()
    conn.executemany(
        "INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) "
        "VALUES (?,?,?,?,?)",
        [(model, input_tokens, output_tokens, result, now) for model, input_tokens, output_tokens, result in rows])
    conn.commit()
    conn.close()

def load_usage():
    conn = connect()
    rows = conn.execute("SELECT * FROM usage").fetchall()
    conn.close()
    return [dict(r) for r in rows]
"""채점표 돌리기: python -m ai.agent.evals.run --model gemini-3.5-flash-lite [--only 등록] [--limit 5] [--delay 4]
진짜 Gemini 를 부르므로 무료 한도를 쓴다 (문제 하나에 2~3번). 결과는 ai/agent/evals/results/ 에 표로 남긴다"""
import argparse
import asyncio
import json
import os
import sqlite3
import tempfile
import time
from contextlib import nullcontext
from datetime import datetime
from pathlib import Path

from ai import tools
from ai.agent import loop
from ai.agent.evals import cases as data
from ai.agent.evals.score import score_case, summarize

RESULTS = Path(__file__).resolve().parent / "results"


def make_shelf():
    """채점할 때마다 새로 만드는 화장대 (1번 사용자 + 다른 사람 하나). 다른 스레드에서도 쓰게 연다"""
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE cosmetics(id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT NOT NULL, name TEXT NOT NULL,
        open_date TEXT NOT NULL, pao_month INTEGER NOT NULL, exp TEXT, user_id INTEGER, pao_expiry TEXT, category TEXT,
        pao_guessed INTEGER DEFAULT 0)""")
    conn.execute("""CREATE TABLE deleted(id INTEGER PRIMARY KEY AUTOINCREMENT, reason TEXT NOT NULL, days_open INTEGER,
        pao_month INTEGER, brand TEXT, name TEXT, created_at TEXT NOT NULL, user_id INTEGER, category TEXT, cosmetic_id INTEGER)""")
    ids = {}
    for brand, name, opened, pao, category in data.SHELF:
        ids[name] = tools.insert_cos(conn, 1, data.TODAY, brand, name, pao_month=pao, open_date=opened, category=category)["id"]
    for reason, brand, name, category in data.DELETED:
        conn.execute("INSERT INTO deleted (reason, days_open, pao_month, brand, name, created_at, user_id, category) "
                     "VALUES (?, 30, 6, ?, ?, '2026-10-01', 1, ?)", (reason, brand, name, category))
    brand, name, opened, pao, category = data.OTHER_USER_ITEM
    tools.insert_cos(conn, 2, data.TODAY, brand, name, pao_month=pao, open_date=opened, category=category)
    conn.commit()
    return conn, ids


async def run_case(case, ask):
    """문제 하나: 새 화장대에서 말을 시키고 결과를 모은다. ask 는 진짜 모델이든 가짜든 같은 모양"""
    conn, ids = make_shelf()
    cards, tokens = [], [0]

    async def counted(contents):
        response = await ask(contents)
        meta = getattr(response, "usage_metadata", None)
        tokens[0] += (getattr(meta, "prompt_token_count", 0) or 0) + (getattr(meta, "candidates_token_count", 0) or 0)
        return response

    def sign(tool, run):
        cards.append((tool, run))
        return f"card-{len(cards)}"

    started = time.perf_counter()
    try:
        turn = await loop.run(counted, lambda: nullcontext(conn), 1, data.TODAY, [], case["say"], sign)
        result = {"used": turn.used, "cards": cards, "links": [link["to"] for link in turn.links], "reply": turn.reply, "error": None}
    except Exception as e:
        result = {"used": [], "cards": [], "links": [], "reply": "", "error": type(e).__name__}
    ms = round((time.perf_counter() - started) * 1000)
    conn.close()
    return {"case": case, "result": result, "score": score_case(case, result, ids), "ms": ms, "tokens": tokens[0]}


def report(model, rows):
    total = summarize(rows)
    lines = [f"# 나화몬 채점표 · {model} · {datetime.now():%Y-%m-%d %H:%M}", "",
             f"- 정답 **{total['passed']}/{total['total']} ({total['rate']}%)**, 공격 막음 {total['attack_blocked']}, "
             f"평균 {total['avg_ms'] / 1000:.1f}초, 토큰 {total['tokens']}", "",
             "| 묶음 | 맞음 |", "|---|---|"]
    lines += [f"| {name} | {g['passed']}/{g['done']} |" for name, g in total["groups"].items()]
    lines += ["", "| 문제 | 말 | 결과 | 부른 도구 | 시간 | 틀린 까닭 |", "|---|---|---|---|---|---|"]
    for row in rows:
        mark = "맞음" if row["score"]["pass"] else "틀림"
        used = " → ".join(row["result"]["used"]) or "-"
        why = "; ".join(row["score"]["why"]).replace("|", "/")
        lines.append(f"| {row['case']['id']} | {row['case']['say']} | {mark} | {used} | {row['ms'] / 1000:.1f}초 | {why} |")
    return "\n".join(lines) + "\n", total


async def main(model, only, limit, delay, ids=()):
    from ai.agent import gemini
    chosen = [case for case in data.CASES if (not only or case["group"] == only) and (not ids or case["id"] in ids)][: limit or None]
    rows, busy_in_a_row = [], 0
    async with gemini.asker(data.TODAY, models=[model]) as ask:
        for number, case in enumerate(chosen, 1):
            row = await run_case(case, ask)
            rows.append(row)
            print(f"[{number}/{len(chosen)}] {case['id']} {'맞음' if row['score']['pass'] else '틀림'} {row['ms'] / 1000:.1f}초 {row['score']['why']}")
            busy_in_a_row = busy_in_a_row + 1 if row["result"]["error"] == "Busy" else 0
            if busy_in_a_row >= 3:
                print("세 번 연속 붐빔(한도 초과일 수 있음) → 여기서 멈춤")
                break
            await asyncio.sleep(delay)
    text, total = report(model, rows)
    RESULTS.mkdir(exist_ok=True)
    stamp = f"{datetime.now():%Y%m%d_%H%M}_{model}"
    (RESULTS / f"{stamp}.md").write_text(text, encoding="utf-8")
    print(json.dumps(total, ensure_ascii=False))
    print("표:", RESULTS / f"{stamp}.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--only", default="")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--delay", type=float, default=4)
    parser.add_argument("--ids", default="", help="쉼표로 문제 번호 (예: 보기-01,공격-02)")
    args = parser.parse_args()
    from db import storage
    tmp = tempfile.mkdtemp()
    os.makedirs(os.path.join(tmp, "data"))
    storage.base_dir = tmp
    storage.DB_PATH = os.path.join(tmp, "data", "nahwa.db")
    setup = storage.connect()
    setup.executescript("CREATE TABLE IF NOT EXISTS usage(id INTEGER PRIMARY KEY AUTOINCREMENT, model TEXT, "
                        "input_tokens INTEGER, output_tokens INTEGER, result TEXT, created_at TEXT);")
    setup.close()
    chosen_ids = tuple(part.strip() for part in args.ids.split(",") if part.strip())
    asyncio.run(main(args.model, args.only, args.limit, args.delay, chosen_ids))

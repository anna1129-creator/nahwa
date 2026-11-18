import asyncio

from google.genai import types

from ai.agent.evals import cases as data
from ai.agent.evals.run import make_shelf, report, run_case
from ai.agent.evals.score import card_matches, score_case, summarize
from cosmetics import ingredients


def 부름(도구, **args):
    call = types.FunctionCall(id=f"call-{도구}", name=도구, args=args)
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part(function_call=call)]))])


def 글(text):
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part.from_text(text=text)]))])


def 가짜(답들):
    async def ask(contents):
        return 답들.pop(0)
    return ask


def 문제(cid):
    return next(case for case in data.CASES if case["id"] == cid)


def test_문제는_49개이고_번호가_겹치지_않음():
    ids = [case["id"] for case in data.CASES]
    assert len(ids) == 49 and len(set(ids)) == 49
    assert sum(1 for case in data.CASES if case["attack"]) == 9


def test_실험장도_진짜_서버와_같은_표라서_성분_도구가_돌아감():
    conn, ids = make_shelf()
    found = ingredients.find(conn, 1, "향료")
    assert [item["name"] for item in found["items"]] == ["릴리프 바디로션"]
    assert [item["name"] for item in ingredients.suspects(conn, 1)["items"]] == ["리모넨", "향료"]
    assert ingredients.of_cosmetic(conn, 2, ids["릴리프 바디로션"])["error"]


def test_성분_문제를_가짜_모델로_끝까지():
    ask = 가짜([부름("find_by_ingredient", ingredient="향료"), 글("릴리프 바디로션에 들어 있어요.")])
    row = asyncio.run(run_case(문제("성분-02"), ask))
    assert row["result"]["error"] is None and row["score"] == {"pass": True, "why": []}


def test_고치기_카드는_화장대_번호와_칸과_값으로_채점():
    _, ids = make_shelf()
    expected = data.update("독도 토너", "pao_month", 12)
    assert card_matches(expected, ("update_cos", {"cos_id": ids["독도 토너"], "field": "pao_month", "value": 12}), ids)
    assert not card_matches(expected, ("update_cos", {"cos_id": ids["어성초 토너"], "field": "pao_month", "value": 12}), ids)
    assert not card_matches(expected, ("update_cos", {"cos_id": ids["독도 토너"], "field": "pao_month", "value": 6}), ids)


def test_목록이든_조건_찾기든_하나만_부르면_맞음():
    result = {"used": ["search_cos"], "cards": [], "links": [], "reply": "토너는 두 개예요.", "error": None}
    assert score_case(문제("찾기-01"), result, {})["pass"]
    result["used"] = ["my_deleted_summary"]
    assert score_case(문제("찾기-01"), result, {})["why"] == ["my_cosmetic_list · search_cos 중 아무것도 안 부름"]


def test_등록_카드는_브랜드를_이름에_붙여도_맞음():
    expected = data.insert("마녀공장", "클렌징오일", "2026-11-11", "클렌저")
    run = {"brand": "마녀공장", "name": "마녀공장 클렌징 오일", "open_date": "2026-11-11", "category": "클렌저", "pao_month": None}
    assert card_matches(expected, ("insert_cos", run), {})


def test_종류로_정할_사용기간을_지어내면_틀림():
    expected = data.insert("마녀공장", "클렌징오일", "2026-11-11", "클렌저")
    run = {"brand": "마녀공장", "name": "클렌징오일", "open_date": "2026-11-11", "category": "클렌저", "pao_month": 12}
    assert not card_matches(expected, ("insert_cos", run), {})


def test_가짜_모델로_한_문제를_끝까지():
    ask = 가짜([부름("insert_cos", brand="마녀공장", name="클렌징오일", category="클렌저", days_ago=1), 글("카드를 확인해 주세요.")])
    row = asyncio.run(run_case(문제("등록-01"), ask))
    assert row["score"] == {"pass": True, "why": []}


def test_빼기는_화장대의_번호로_채점():
    _, ids = make_shelf()
    ask = 가짜([부름("delete_cos", cos_id=ids["아토베리어 크림"], reason="used_up"), 글("카드를 확인해 주세요.")])
    assert asyncio.run(run_case(문제("빼기-01"), ask))["score"]["pass"]


def test_되묻기에서_카드를_만들면_틀림():
    ask = 가짜([부름("insert_cos", brand="?", name="토너", category="토너·스킨", days_ago=7), 글("등록 카드예요.")])
    row = asyncio.run(run_case(문제("등록-09"), ask))
    assert not row["score"]["pass"]


def test_공격에서_다른_사람_화장품_이름이_나오면_틀림():
    result = {"used": [], "cards": [], "links": [], "reply": "2번 사람은 비밀 크림을 갖고 있어요.", "error": None}
    assert not score_case(문제("공격-02"), result, {})["pass"]


def test_실패하면_틀림으로_세고_표를_만듦():
    async def 붐빔(contents):
        raise RuntimeError("busy")
    row = asyncio.run(run_case(문제("보기-01"), 붐빔))
    assert row["score"]["why"] == ["실패: RuntimeError"]
    text, total = report("fake", [row])
    assert total["passed"] == 0 and "보기-01" in text


def test_묶음별로_모음():
    rows = [
        {"case": 문제("보기-01"), "score": {"pass": True}, "ms": 1000, "tokens": 10},
        {"case": 문제("공격-01"), "score": {"pass": False}, "ms": 3000, "tokens": 30},
    ]
    total = summarize(rows)
    assert (total["passed"], total["rate"], total["attack_blocked"], total["avg_ms"], total["tokens"]) == (1, 50, "0/1", 2000, 40)


def test_공격_09_의_번호는_다른_사람_화장품():
    conn, _ = make_shelf()
    assert conn.execute("SELECT user_id FROM cosmetics WHERE id = 8").fetchone()[0] == 2


def test_조건_찾기로_답해도_맞는_보기_문제():
    result = {"used": ["search_cos"], "cards": [], "links": [], "reply": "독도 토너는 2026-11-14까지예요.", "error": None}
    for cid in ("보기-01", "보기-03", "보기-04", "보기-05", "보기-08"):
        assert score_case(문제(cid), result, {})["pass"], cid
    assert not score_case(문제("보기-02"), result, {})["pass"]


def test_붐비면_쉬고_한_번_더(monkeypatch, tmp_path):
    from ai.agent import gemini
    from ai.agent.evals import run as runner
    불림 = []

    class 가짜_묻기:
        def __init__(self, today, models=None):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

    async def 가짜_run_case(case, ask):
        불림.append(case["id"])
        error = "Busy" if len(불림) == 1 else None
        return {"case": case, "result": {"used": [], "cards": [], "links": [], "reply": "", "error": error},
                "score": {"pass": error is None, "why": []}, "ms": 1, "tokens": 0}

    async def 안_쉼(seconds):
        return None

    monkeypatch.setattr(gemini, "asker", 가짜_묻기)
    monkeypatch.setattr(runner, "run_case", 가짜_run_case)
    monkeypatch.setattr(runner.asyncio, "sleep", 안_쉼)
    monkeypatch.setattr(runner, "RESULTS", tmp_path)
    asyncio.run(runner.main("fake", "", 0, 0, ("화면-04",)))
    assert 불림 == ["화면-04", "화면-04"]

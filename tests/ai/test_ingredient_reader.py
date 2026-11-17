import asyncio

from ai import gemini_json, ingredient_reader


def test_모델이_보낸_목록을_정리함():
    assert ingredient_reader.clean_result('{"ingredients": ["정제수", " 글리세린 ", "정제수", 3, ""]}') == ["정제수", "글리세린"]


def test_모양이_이상하면_빈_목록():
    assert ingredient_reader.clean_result("전성분: 정제수") == []
    assert ingredient_reader.clean_result('{"ingredients": "정제수"}') == []
    assert ingredient_reader.clean_result('["정제수"]') == []


def test_읽은_결과는_ing_로_따로_적음(monkeypatch):
    적은 = []

    class 쓴_양:
        prompt_token_count = 900
        candidates_token_count = 30

    class 모델들:
        async def generate_content(self, model, contents, config):
            return type("답", (), {"text": '{"ingredients": ["정제수", "판테놀"]}', "usage_metadata": 쓴_양()})()

    class 비동기:
        models = 모델들()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

    async def 적기(model, i, o, result):
        적은.append(result)

    monkeypatch.setattr(gemini_json.genai, "Client", lambda api_key=None: type("손님", (), {"aio": 비동기()})())
    monkeypatch.setattr(ingredient_reader.vision, "record", 적기)
    monkeypatch.setattr(ingredient_reader.vision, "shrink", lambda data, side: data)
    assert asyncio.run(ingredient_reader.read(b"jpeg")) == ["정제수", "판테놀"]
    assert 적은 == ["ing_ok"]

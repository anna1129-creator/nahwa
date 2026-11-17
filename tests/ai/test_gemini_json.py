import asyncio

import pytest
from google.genai import errors

from ai import gemini_json, vision
from tests.ai.test_vision import 가짜_AI, 가짜응답


def 차려(monkeypatch, 답들):
    부른, 적은 = [], []

    async def 적기(model, i, o, result):
        적은.append((model, result))

    monkeypatch.setattr(gemini_json.genai, "Client", 가짜_AI(답들, 부른))
    monkeypatch.setattr(vision, "record", 적기)
    return 부른, 적은


def 그대로(text):
    return text, "ok"


def test_한도가_찬_모델은_건너뛰고_답한_모델을_알려_줌(monkeypatch):
    부른, 적은 = 차려(monkeypatch, [errors.ClientError(429, {}), '{"a": 1}'])
    assert asyncio.run(gemini_json.ask(["물음"], "role", 그대로, models=["m1", "m2", "m3"])) == ('{"a": 1}', "m2")
    assert 부른 == ["m1", "m2"]
    assert 적은 == [("m2", "role_ok")]


def test_두_번_붐비면_그만두고_busy_로_적음(monkeypatch):
    부른, 적은 = 차려(monkeypatch, [errors.ServerError(503, {}), errors.ServerError(503, {})])
    with pytest.raises(vision.Busy):
        asyncio.run(gemini_json.ask(["물음"], "role", 그대로, models=["m1", "m2", "m3"]))
    assert 부른 == ["m1", "m2"]
    assert 적은 == [("m1", "role_busy")]


def test_다른_오류는_error_로_적고_올려_보냄(monkeypatch):
    _, 적은 = 차려(monkeypatch, [errors.ClientError(400, {})])
    with pytest.raises(errors.ClientError):
        asyncio.run(gemini_json.ask(["물음"], "ing", 그대로, models=["m1"]))
    assert 적은 == [("m1", "ing_error")]


def test_오래_걸리면_붐빈_것으로_보고_다음_모델로(monkeypatch):
    _, 적은 = 차려(monkeypatch, [])
    부른 = []

    class 느린_손님:
        def __init__(self, api_key=None):
            self.aio = self.models = self

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def generate_content(self, model, contents, config):
            부른.append(model)
            if model == "m1":
                await asyncio.sleep(1)
            return 가짜응답("{}")

    monkeypatch.setattr(gemini_json.genai, "Client", 느린_손님)
    assert asyncio.run(gemini_json.ask(["물음"], "role", 그대로, models=["m1", "m2"], seconds=0.05)) == ("{}", "m2")
    assert 부른 == ["m1", "m2"]
    assert 적은 == [("m2", "role_ok")]

import asyncio
from datetime import date

import pytest

from ai.agent import gemini


def 가짜_손님(느린_모델, 부른_모델):
    class 모델들:
        async def generate_content(self, model, contents, config):
            부른_모델.append(model)
            if model in 느린_모델:
                await asyncio.sleep(1)
            return type("답", (), {"usage_metadata": None})()

    class 비동기:
        def __init__(self):
            self.models = 모델들()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

    class 손님:
        def __init__(self, api_key=None):
            self.aio = 비동기()

    return 손님


def 묻기(monkeypatch, 느린_모델):
    부른_모델, 기록 = [], []

    async def 적기(model, i, o, result):
        기록.append((model, result))

    monkeypatch.setattr(gemini.genai, "Client", 가짜_손님(느린_모델, 부른_모델))
    monkeypatch.setattr(gemini.vision, "record", 적기)
    monkeypatch.setattr(gemini, "CALL_SECONDS", 0.05)

    async def 한_번():
        async with gemini.asker(date(2026, 11, 13)) as ask:
            return await ask([])

    return 한_번, 부른_모델, 기록


def test_빠른_lite_를_먼저_부름(monkeypatch):
    한_번, 부른_모델, 기록 = 묻기(monkeypatch, [])
    asyncio.run(한_번())
    assert 부른_모델 == ["gemini-3.5-flash-lite"]
    assert 기록 == [("gemini-3.5-flash-lite", "chat")]


def test_너무_느리면_다음_모델로(monkeypatch):
    한_번, 부른_모델, 기록 = 묻기(monkeypatch, ["gemini-3.5-flash-lite"])
    asyncio.run(한_번())
    assert 부른_모델 == gemini.CHAT_MODELS[:2]
    assert 기록 == [("gemini-3.5-flash-lite", "chat_slow"), (gemini.CHAT_MODELS[1], "chat")]


def test_두_번_느리면_붐빈다고_멈춤(monkeypatch):
    한_번, 부른_모델, 기록 = 묻기(monkeypatch, gemini.CHAT_MODELS)
    with pytest.raises(gemini.Busy):
        asyncio.run(한_번())
    assert 부른_모델 == gemini.CHAT_MODELS[:2]
    assert [result for _, result in 기록] == ["chat_slow", "chat_slow", "chat_busy"]


def test_한_번_말하는_동안_쓴_토큰을_모아_둠(monkeypatch):
    class 쓴_양:
        prompt_token_count = 1200
        candidates_token_count = 80

    class 모델들:
        async def generate_content(self, model, contents, config):
            return type("답", (), {"usage_metadata": 쓴_양()})()

    class 비동기:
        models = 모델들()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

    async def 적기(model, i, o, result):
        return None

    monkeypatch.setattr(gemini.genai, "Client", lambda api_key=None: type("손님", (), {"aio": 비동기()})())
    monkeypatch.setattr(gemini.vision, "record", 적기)

    async def 두_번():
        async with gemini.asker(date(2026, 11, 13)) as ask:
            await ask([])
            await ask([])
            return ask.spent

    assert asyncio.run(두_번()) == {"model": "gemini-3.5-flash-lite", "tokens_in": 2400, "tokens_out": 160}

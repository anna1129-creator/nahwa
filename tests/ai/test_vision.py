import asyncio
import threading

import pytest
from google.genai import errors
from ai import vision

def test_빈칸채우기():
    old = {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": None}
    new = {"brand": None, "name": None, "pao_month": 12}
    result = vision.merge_read(old,new)
    assert result == {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": 12}

def test_빈칸돌려주기():
    read = {"brand": "밀크터치", "name": "크림", "pao_month": 12}
    result = vision.missing_fields(read)
    assert result == []

def test_사용기간_숫자():
    result = vision.clean_result('{"brand": "밀크터치", "name": "크림", "pao_month": 12}')
    assert result["pao_month"] == 12

def test_사용기간_글자로_와도_숫자로():
    for sent in ['"12"', '"12M"', '"12 M"', '"12개월"', '12.0']:
        result = vision.clean_result('{"brand": null, "name": null, "pao_month": ' + sent + '}')
        assert result["pao_month"] == 12

def test_사용기간이_아닌_값은_버림():
    for sent in ['"2027.05"', '"12M 이후"', 'true', '0', '120', '"없음"', 'null']:
        result = vision.clean_result('{"brand": null, "name": null, "pao_month": ' + sent + '}')
        assert result["pao_month"] is None

def test_JSON이_아니면_모두_빈칸():
    assert vision.clean_result('{"brand": "토너", "name": "수분') == {"brand": None, "name": None, "pao_month": None}
    assert vision.clean_result('[12]') == {"brand": None, "name": None, "pao_month": None}

class 가짜응답:
    def __init__(self, text):
        self.text = text
        self.usage_metadata = type("쓴양", (), {"prompt_token_count": 10, "candidates_token_count": 5})()

def 가짜_AI(답들, 부른_모델):
    class 모델들:
        async def generate_content(self, model, contents, config):
            부른_모델.append(model)
            답 = 답들.pop(0)
            if isinstance(답, Exception):
                raise 답
            return 가짜응답(답)
    class 비동기_손님:
        def __init__(self):
            self.models = 모델들()
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            return None
    class 손님:
        def __init__(self, api_key=None):
            self.aio = 비동기_손님()
    return 손님

def test_하루_한도가_차면_다음_모델로(monkeypatch):
    기록 = []
    부른_모델 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 기록.extend(rows))
    답들 = [errors.ClientError(429, {}), '{"brand": "랑콤", "name": "UV", "pao_month": 12}']
    monkeypatch.setattr(vision.genai, "Client", 가짜_AI(답들, 부른_모델))
    assert asyncio.run(vision.ask_ai(b"x"))["pao_month"] == 12
    assert 부른_모델 == vision.MODELS[:2]
    assert 기록 == [(vision.MODELS[1], 10, 5, "success")]

def test_붐비면_다음_모델로_한_번_더(monkeypatch):
    기록 = []
    부른_모델 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 기록.extend(rows))
    답들 = [errors.ServerError(503, {}), '{"brand": "랑콤", "name": "UV", "pao_month": 12}']
    monkeypatch.setattr(vision.genai, "Client", 가짜_AI(답들, 부른_모델))
    assert asyncio.run(vision.ask_ai(b"x"))["pao_month"] == 12
    assert 부른_모델 == vision.MODELS[:2]
    assert 기록 == [(vision.MODELS[1], 10, 5, "success")]

def test_두_번_붐비면_더_안_부르고_Busy(monkeypatch):
    기록 = []
    부른_모델 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 기록.extend(rows))
    답들 = [errors.ServerError(503, {}), errors.ServerError(503, {})]
    monkeypatch.setattr(vision.genai, "Client", 가짜_AI(답들, 부른_모델))
    with pytest.raises(vision.Busy):
        asyncio.run(vision.ask_ai(b"x"))
    assert 부른_모델 == vision.MODELS[:2]
    assert 기록 == [(vision.MODEL, 0, 0, "busy")]

def test_모든_모델의_하루_한도가_차면_Busy(monkeypatch):
    기록 = []
    부른_모델 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 기록.extend(rows))
    답들 = [errors.ClientError(429, {}) for _ in vision.MODELS]
    monkeypatch.setattr(vision.genai, "Client", 가짜_AI(답들, 부른_모델))
    with pytest.raises(vision.Busy):
        asyncio.run(vision.ask_ai(b"x"))
    assert 부른_모델 == vision.MODELS
    assert 기록 == [(vision.MODEL, 0, 0, "busy")]

def test_다른_오류는_다음_모델로_안_감(monkeypatch):
    기록 = []
    부른_모델 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 기록.extend(rows))
    monkeypatch.setattr(vision.genai, "Client", 가짜_AI([errors.ClientError(400, {})], 부른_모델))
    with pytest.raises(errors.ClientError):
        asyncio.run(vision.ask_ai(b"x"))
    assert 부른_모델 == vision.MODELS[:1]
    assert 기록 == [(vision.MODEL, 0, 0, "error")]

def test_사진은_줄여서_한_번만_보냄(monkeypatch):
    보낸_사진 = []
    async def 가짜_읽기(사진):
        보낸_사진.append(사진)
        return {"brand": "밀크터치", "name": "크림", "pao_month": None}
    monkeypatch.setattr(vision, "shrink", lambda 사진: b"small")
    monkeypatch.setattr(vision, "ask_ai", 가짜_읽기)
    asyncio.run(vision.read_photo(b"original"))
    assert 보낸_사진 == [b"small"]

def test_사용량_기록은_한_일꾼이_모아서_씀(monkeypatch):
    쓴_스레드 = []
    monkeypatch.setattr(vision.usage, "add_usages", lambda rows: 쓴_스레드.extend(threading.current_thread().name for _ in rows))

    async def 한꺼번에():
        await asyncio.gather(*(vision.record("m", 1, 1, "chat") for _ in range(5)))

    asyncio.run(한꺼번에())
    assert len(쓴_스레드) == 5
    assert len(set(쓴_스레드)) == 1 and 쓴_스레드[0].startswith("usage-writer")
def _jpeg(width, height):
    import io
    from PIL import Image
    out = io.BytesIO()
    Image.new("RGB", (width, height), (200, 180, 160)).save(out, format="JPEG", quality=90)
    return out.getvalue()

def test_이미_작은_JPEG_는_다시_압축하지_않음():
    small = _jpeg(1000, 750)
    assert vision.shrink(small) is small

def test_상자_사진은_1600px_까지_줄이지_않음():
    photo = _jpeg(1200, 1600)
    assert vision.shrink(photo) is photo

def test_큰_사진은_긴_쪽을_줄임():
    import io
    from PIL import Image
    result = vision.shrink(_jpeg(3000, 2000), 1600)
    assert Image.open(io.BytesIO(result)).size == (1600, 1067)

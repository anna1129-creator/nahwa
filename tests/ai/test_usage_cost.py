import os
from datetime import date

import pytest

from ai import usage
from db import storage


@pytest.fixture
def 임시_DB(tmp_path, monkeypatch):
    os.makedirs(tmp_path / "data")
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "data" / "nahwa.db"))
    monkeypatch.setattr(usage, "PRICE_IN", 1000)
    monkeypatch.setattr(usage, "PRICE_OUT", 4000)


def 기록(created_at, input_tokens, output_tokens):
    conn = storage.connect()
    conn.execute("INSERT INTO usage (model, input_tokens, output_tokens, result, created_at) VALUES ('m', ?, ?, 'chat', ?)",
                 (input_tokens, output_tokens, created_at))
    conn.commit()
    conn.close()


def test_이번_달과_오늘_비용은_그_기간_기록만_더함(임시_DB):
    today = date.today()
    기록(f"{today} 09:00:00", 1_000_000, 0)
    기록(f"{str(today)[:7]}-01 00:00:00", 0, 1_000_000)
    기록("2020-01-15 10:00:00", 5_000_000, 5_000_000)
    assert usage.today_cost() == (1000 if today.day != 1 else 5000)
    assert usage.month_cost() == 5000


def test_예산이_없으면_DB를_읽지_않고_넘어감(임시_DB, monkeypatch):
    monkeypatch.setattr(usage, "cost_since", lambda prefix: pytest.fail("DB 를 읽으면 안 됨"))
    assert usage.over_budget(0) is False

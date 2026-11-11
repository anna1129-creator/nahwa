import asyncio

import pytest

from ai import usage, usage_writer
from db import storage


def test_한꺼번에_온_기록이_모두_남음(app):
    async def 한꺼번에():
        await asyncio.gather(*(usage_writer.write("gemini-test", 10, 5, "chat") for _ in range(30)))

    asyncio.run(한꺼번에())
    conn = storage.connect()
    count = conn.execute("SELECT COUNT(*) FROM usage WHERE model = 'gemini-test'").fetchone()[0]
    conn.close()
    assert count == 30


def test_쓰다가_실패하면_기다리던_쪽에_알림(app, monkeypatch):
    def 고장(rows):
        raise RuntimeError("disk full")

    monkeypatch.setattr(usage, "add_usages", 고장)
    with pytest.raises(RuntimeError):
        asyncio.run(usage_writer.write("gemini-test", 1, 1, "chat"))

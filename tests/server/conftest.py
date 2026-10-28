import os
import runpy

import pytest

from db import storage
from server import settings


@pytest.fixture
def app(tmp_path, monkeypatch):
    """임시 DB 로 켠 서버 (진짜 data/ 는 건드리지 않는다)"""
    os.makedirs(tmp_path / "data")
    monkeypatch.setattr(storage, "base_dir", str(tmp_path))
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "data" / "nahwa.db"))
    monkeypatch.setattr(settings, "SECRET_KEY", "test-only")
    runpy.run_module("db.setup", run_name="__main__")
    from server.main import app
    return app

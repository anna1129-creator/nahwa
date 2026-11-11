"""Gemini 사용량 기록을 일꾼 하나가 모아서 쓴다.
SQLite 는 한 번에 한 곳만 쓸 수 있어서, 요청마다 따로 쓰면 서로 차례를 기다린다 (11/11 측정: 400번 쓰는 데 모두 70초, 가장 오래 4.6초).
일꾼이 그사이 쌓인 기록을 commit 한 번으로 쓰고, 기다리던 요청들에게 끝났다고 알린다"""
import asyncio
import queue
import threading
from concurrent.futures import Future

from ai import usage

MAX_BATCH = 200

_jobs = queue.Queue()
_start = threading.Lock()
_worker = None


def _work():
    while True:
        jobs = [_jobs.get()]
        while len(jobs) < MAX_BATCH:
            try:
                jobs.append(_jobs.get_nowait())
            except queue.Empty:
                break
        try:
            usage.add_usages([row for row, _ in jobs])
        except Exception as e:
            for _, done in jobs:
                done.set_exception(e)
        else:
            for _, done in jobs:
                done.set_result(None)


def _ensure_worker():
    global _worker
    with _start:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_work, name="usage-writer", daemon=True)
            _worker.start()


async def write(model, input_tokens, output_tokens, result):
    """기록을 줄에 세우고, 일꾼이 그 묶음을 다 쓸 때까지 기다린다 (기다리는 동안 이벤트 루프는 다른 요청을 처리한다)"""
    _ensure_worker()
    done = Future()
    _jobs.put(((model, input_tokens, output_tokens, result), done))
    await asyncio.wrap_future(done)

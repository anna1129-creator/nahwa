"""확인 카드 · 되돌리기 표를 한 번만 쓰게 한다.
쿠키에 적으면 두 요청이 동시에 올 때 둘 다 아직 안 적힌 쿠키를 들고 오므로, 서버 DB 에 먼저 적은 요청만 실행한다"""
from datetime import datetime, timedelta

FMT = "%Y-%m-%d %H:%M:%S"
KEEP = timedelta(days=1)


def claim(conn, kind, nonce, user_id, now=None):
    """처음 적었으면 True, 이미 누가 적었으면 False. 카드는 30분, 되돌리기는 10분이면 끝나므로 하루 지난 줄은 지운다"""
    now = now or datetime.now()
    conn.execute("DELETE FROM chat_cards WHERE created_at < ?", ((now - KEEP).strftime(FMT),))
    cur = conn.execute("INSERT OR IGNORE INTO chat_cards (kind, nonce, user_id, created_at) VALUES (?, ?, ?, ?)",
                       (kind, nonce, user_id, now.strftime(FMT)))
    conn.commit()
    return cur.rowcount == 1


def release(conn, kind, nonce):
    """실행이 실패했을 때 다시 누를 수 있게 지운다"""
    conn.execute("DELETE FROM chat_cards WHERE kind = ? AND nonce = ?", (kind, nonce))
    conn.commit()

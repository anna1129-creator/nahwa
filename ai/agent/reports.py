"""나화몬 답변 신고 (Play 정책: AI 가 만든 글을 앱 안에서 신고할 수 있어야 한다). 신고한 대화만 남는다"""
from datetime import datetime


def add(conn, user_id, question, answer, reason):
    conn.execute("INSERT INTO chat_reports (user_id, question, answer, reason, created_at) VALUES (?, ?, ?, ?, ?)",
                 (user_id, question, answer, reason, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()


def recent(conn, limit=20):
    rows = conn.execute("SELECT question, answer, reason, created_at FROM chat_reports ORDER BY id DESC LIMIT ?",
                        (limit,)).fetchall()
    return [dict(row) for row in rows]

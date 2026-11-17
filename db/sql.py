"""여러 곳에서 같이 쓰는 SQL 조각"""

ESCAPE = "\\"


def like_pattern(text):
    """'향료' → '%향료%'. 사용자가 적은 % _ 와 역슬래시가 와일드카드로 읽히지 않게 한다. SQL 에는 ESCAPE '\\' 와 같이 쓴다"""
    escaped = text.replace(ESCAPE, ESCAPE * 2).replace("%", ESCAPE + "%").replace("_", ESCAPE + "_")
    return f"%{escaped}%"


def prefix_range(prefix):
    """'2026-11' → ('2026-11', '2026-11~'). created_at >= ? AND created_at < ? 로 그 달(그날) 전체를 고른다.
    '~' 는 숫자 · 빈칸 · 콜론보다 뒤 글자라 그 앞부분으로 시작하는 글자가 모두 들어가고, LIKE 와 달리 인덱스를 탈 수 있다"""
    return prefix, prefix + "~"

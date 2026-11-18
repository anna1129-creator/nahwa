"""나화 DB 의 표 모양을 한 곳에 모은 것.
PRAGMA user_version 에 몇 단계까지 바꿨는지 적어 두고, 연결할 때 남은 단계만 돈다.
이미 끝난 DB 는 숫자 하나만 읽고 지나간다"""

BASE_TABLES = [
    """CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        google_sub TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS cosmetics(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        brand TEXT NOT NULL,
        name TEXT NOT NULL,
        open_date TEXT NOT NULL,
        pao_month INTEGER NOT NULL,
        exp TEXT,
        user_id INTEGER,
        pao_expiry TEXT,
        category TEXT,
        pao_guessed INTEGER DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS deleted(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        reason TEXT NOT NULL,
        days_open INTEGER,
        pao_month INTEGER,
        brand TEXT,
        name TEXT,
        created_at TEXT NOT NULL,
        user_id INTEGER,
        category TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS push_subscriptions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        endpoint TEXT NOT NULL UNIQUE,
        p256dh TEXT NOT NULL,
        auth TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS usage(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model TEXT NOT NULL,
        input_tokens INTEGER NOT NULL,
        output_tokens INTEGER NOT NULL,
        result TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS garden_plots(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        slot INTEGER NOT NULL,
        kind TEXT NOT NULL,
        planted_at TEXT NOT NULL,
        watered_at TEXT,
        watered2_at TEXT,
        pest INTEGER NOT NULL DEFAULT 0,
        UNIQUE(user_id, slot)
    )""",
    """CREATE TABLE IF NOT EXISTS garden_picks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        picked_at TEXT NOT NULL,
        rare TEXT NOT NULL DEFAULT ''
    )""",
    """CREATE TABLE IF NOT EXISTS garden_stats(
        user_id INTEGER PRIMARY KEY,
        seeds INTEGER NOT NULL,
        score INTEGER NOT NULL DEFAULT 0,
        picked INTEGER NOT NULL DEFAULT 0,
        gift_day TEXT,
        coupons_made INTEGER NOT NULL DEFAULT 0,
        coupons_used INTEGER NOT NULL DEFAULT 0,
        coupon_day TEXT,
        coupon_today INTEGER NOT NULL DEFAULT 0,
        tickets_made INTEGER NOT NULL DEFAULT 0,
        extra_slots INTEGER NOT NULL DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS garden_rpg(
        user_id INTEGER PRIMARY KEY,
        exp INTEGER NOT NULL DEFAULT 0,
        tonics INTEGER NOT NULL DEFAULT 0,
        quest_day TEXT,
        q_water INTEGER NOT NULL DEFAULT 0,
        q_plant INTEGER NOT NULL DEFAULT 0,
        q_pick INTEGER NOT NULL DEFAULT 0,
        q_deliver INTEGER NOT NULL DEFAULT 0,
        q_claimed TEXT NOT NULL DEFAULT ''
    )""",
    """CREATE TABLE IF NOT EXISTS village(
        user_id INTEGER PRIMARY KEY,
        honey INTEGER NOT NULL DEFAULT 0,
        seed_day TEXT,
        seed_bought INTEGER NOT NULL DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS village_buildings(
        user_id INTEGER NOT NULL,
        kind TEXT NOT NULL,
        level INTEGER NOT NULL DEFAULT 1,
        opened INTEGER NOT NULL DEFAULT 0,
        work_end TEXT,
        made_at TEXT,
        job TEXT,
        job_end TEXT,
        PRIMARY KEY(user_id, kind)
    )""",
    """CREATE TABLE IF NOT EXISTS village_items(
        user_id INTEGER NOT NULL,
        item TEXT NOT NULL,
        count INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, item)
    )""",
    """CREATE TABLE IF NOT EXISTS village_orders(
        user_id INTEGER NOT NULL,
        slot INTEGER NOT NULL,
        who TEXT NOT NULL DEFAULT '',
        wants TEXT NOT NULL DEFAULT '',
        honey INTEGER NOT NULL DEFAULT 0,
        exp INTEGER NOT NULL DEFAULT 0,
        gift TEXT NOT NULL DEFAULT '',
        ready_at TEXT NOT NULL,
        PRIMARY KEY(user_id, slot)
    )""",
    """CREATE TABLE IF NOT EXISTS village_decor(
        user_id INTEGER NOT NULL,
        spot INTEGER NOT NULL,
        kind TEXT NOT NULL,
        PRIMARY KEY(user_id, spot)
    )""",
    """CREATE TABLE IF NOT EXISTS quiz_state(
        user_id INTEGER PRIMARY KEY,
        gift INTEGER NOT NULL DEFAULT 0,
        used INTEGER NOT NULL DEFAULT 0
    )""",
    """CREATE TABLE IF NOT EXISTS quiz_results(
        user_id INTEGER NOT NULL,
        quiz TEXT NOT NULL,
        result TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(user_id, quiz)
    )""",
    "CREATE TABLE IF NOT EXISTS visits(user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))",
    "CREATE TABLE IF NOT EXISTS app_opens(user_id INTEGER NOT NULL, day TEXT NOT NULL, UNIQUE(user_id, day))",
    """CREATE TABLE IF NOT EXISTS chat_reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        reason TEXT NOT NULL,
        created_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS agent_runs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        status TEXT NOT NULL,
        rounds INTEGER NOT NULL DEFAULT 0,
        tools TEXT NOT NULL DEFAULT '[]',
        cards INTEGER NOT NULL DEFAULT 0,
        links INTEGER NOT NULL DEFAULT 0,
        ms INTEGER NOT NULL DEFAULT 0,
        error TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL
    )""",
]

LATER_COLUMNS = [
    ("cosmetics", "user_id", "INTEGER"),
    ("cosmetics", "pao_expiry", "TEXT"),
    ("cosmetics", "category", "TEXT"),
    ("cosmetics", "pao_guessed", "INTEGER DEFAULT 0"),
    ("deleted", "user_id", "INTEGER"),
    ("deleted", "category", "TEXT"),
    ("garden_stats", "coupons_used", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_stats", "coupon_day", "TEXT"),
    ("garden_stats", "coupon_today", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_stats", "tickets_made", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_stats", "extra_slots", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_stats", "coupons_made", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_plots", "pest", "INTEGER NOT NULL DEFAULT 0"),
    ("garden_picks", "rare", "TEXT NOT NULL DEFAULT ''"),
    ("garden_rpg", "q_deliver", "INTEGER NOT NULL DEFAULT 0"),
]


def columns(conn, table):
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def _add_column(conn, table, column, kind):
    if column in columns(conn, table):
        return False
    conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
    return True


def _base(conn):
    for sql in BASE_TABLES:
        conn.execute(sql)
    for table, column, kind in LATER_COLUMNS:
        if _add_column(conn, table, column, kind) and (table, column) == ("garden_stats", "coupons_made"):
            conn.execute("UPDATE garden_stats SET coupons_made = coupons_used")


INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_cosmetics_user ON cosmetics(user_id, pao_expiry)",
    "CREATE INDEX IF NOT EXISTS idx_deleted_user ON deleted(user_id, reason)",
    "CREATE INDEX IF NOT EXISTS idx_push_user ON push_subscriptions(user_id)",
    "CREATE INDEX IF NOT EXISTS idx_users_created ON users(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_usage_created ON usage(created_at, input_tokens, output_tokens)",
    "CREATE INDEX IF NOT EXISTS idx_runs_created ON agent_runs(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_picks_user ON garden_picks(user_id)",
    "CREATE INDEX IF NOT EXISTS idx_visits_day ON visits(day, user_id)",
    "CREATE INDEX IF NOT EXISTS idx_app_opens_day ON app_opens(day, user_id)",
]


def _indexes(conn):
    for sql in INDEXES:
        conn.execute(sql)


def _chat_cards(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS chat_cards(
        kind TEXT NOT NULL,
        nonce TEXT NOT NULL,
        user_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY(kind, nonce)
    )""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_chat_cards_created ON chat_cards(created_at)")


def _chat_quota(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS chat_quota(
        user_id INTEGER NOT NULL,
        day TEXT NOT NULL,
        count INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, day)
    )""")


def _run_tokens(conn):
    _add_column(conn, "agent_runs", "model", "TEXT NOT NULL DEFAULT ''")
    _add_column(conn, "agent_runs", "tokens_in", "INTEGER NOT NULL DEFAULT 0")
    _add_column(conn, "agent_runs", "tokens_out", "INTEGER NOT NULL DEFAULT 0")


def _deleted_link(conn):
    _add_column(conn, "deleted", "cosmetic_id", "INTEGER")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_deleted_cosmetic ON deleted(cosmetic_id)")


def _ingredients(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS ingredients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    )""")
    conn.execute("""CREATE TABLE IF NOT EXISTS cosmetic_ingredients(
        user_id INTEGER NOT NULL,
        cosmetic_id INTEGER NOT NULL,
        ingredient_id INTEGER NOT NULL,
        position INTEGER NOT NULL,
        PRIMARY KEY(cosmetic_id, ingredient_id)
    )""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ci_ingredient ON cosmetic_ingredients(ingredient_id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_ci_user ON cosmetic_ingredients(user_id, cosmetic_id)")


def _ingredient_roles(conn):
    """성분이 화장품에서 주로 하는 일 (AI 분류, 모든 사람이 같이 쓴다). role 이 NULL 이면 아직 분류하지 않은 것"""
    _add_column(conn, "ingredients", "role", "TEXT")
    _add_column(conn, "ingredients", "inci", "TEXT")
    _add_column(conn, "ingredients", "role_by", "TEXT")
    _add_column(conn, "ingredients", "checked_at", "TEXT")


def _role_guesses(conn):
    """한 사람의 묶음에서 나온 분류는 짐작(guess)으로만 두고, 다른 사람의 묶음에서도 같은 답이 나와야 role 로 정한다.
    retry_after 전에는 다시 묻지 않는다 (답을 못 받았거나 두 답이 달랐을 때).
    8단계에서 한 사람의 답으로 정해 둔 role 은 주인을 모르는 짐작으로 내린다"""
    _add_column(conn, "ingredients", "guess", "TEXT")
    _add_column(conn, "ingredients", "guess_inci", "TEXT")
    _add_column(conn, "ingredients", "guess_from", "INTEGER")
    _add_column(conn, "ingredients", "retry_after", "TEXT")
    conn.execute("UPDATE ingredients SET guess = role, guess_inci = inci, role = NULL, inci = NULL, role_by = NULL, checked_at = NULL "
                 "WHERE role IS NOT NULL")


STEPS = [_base, _indexes, _chat_cards, _chat_quota, _run_tokens, _deleted_link, _ingredients, _ingredient_roles, _role_guesses]
LATEST = len(STEPS)


def version(conn):
    return conn.execute("PRAGMA user_version").fetchone()[0]


def migrate(conn):
    """남은 단계를 한 트랜잭션으로 돈다. 다른 연결이 동시에 하려고 하면 BEGIN IMMEDIATE 에서 기다렸다가 버전을 다시 읽는다"""
    if version(conn) >= LATEST:
        return LATEST
    conn.commit()
    conn.execute("BEGIN IMMEDIATE")
    try:
        for number in range(version(conn) + 1, LATEST + 1):
            STEPS[number - 1](conn)
        conn.execute(f"PRAGMA user_version = {LATEST}")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return LATEST

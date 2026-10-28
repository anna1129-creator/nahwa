"""
재미로 보는 심리테스트 (나화몬 방)
질문마다 A/B 중 하나를 고르면 결과 유형이 나오고, 그 유형으로 꾸민 나화몬 카드를 보여 준다.
테스트 한 번에 티켓 한 장. 처음 들어오면 한 장을 주고, 그 뒤로는 정원에서 점수 100점으로 바꾼다.
고른 답은 저장하지 않고, 마지막으로 나온 결과 유형만 저장한다.
"""
from datetime import datetime
from game import garden
from db import storage

# ── 뷰티: 내 화장대 속 숨은 캐릭 찾기 ── (질문, A, B)
BEAUTY_QUESTIONS = [
    ("드디어 시작된 대형 뷰티 세일 기간! 매장에 들어선 나의 첫 행동은?",
     "오늘 사기로 한 거만 딱 집고 나온다! 메모장 켜고 빛의 속도로 스캔",
     "우와 이것도 예쁘고 저것도 예쁘다! 눈에 띄는 신상 테스트해 보느라 신남"),
    ("최애 틴트를 잃어버렸다... 엉엉! 이때 나의 반응은?",
     "속상하지만 어쩌겠어... 바로 검색해서 똑같은 제품 당일 배송으로 재주문!",
     "아 나의 분신 같은 아이였는데... 우울해하며 비슷한 색 다른 브랜드 틴트 탐색!"),
    ("다 쓴 수분크림 튜브! 속 안에 크림이 좀 남은 것 같은데...?",
     "아까워! 가위로 싹둑 잘라서 안쪽까지 싹싹 긁어 써야 마음 편함",
     "고생했다 크림아~ 미련 없이 쓰레기통으로 잘 가 인사해 줌"),
    ("친구가 \"오늘 너 얼굴에서 빛이 난다! 화장 잘 됐다!\" 했을 때 나는?",
     "어? 오늘 피부 표현 잘 됐나 보네? (겉으론 무던한 척 속으로 뿌듯)",
     "히히 진짜?! 오늘 신상 베이스 썼잖아~ 신나서 무슨 제품인지 TMI 폭발"),
    ("아침에 눈떴는데 외출 15분 전! 나의 메이크업 전략은?",
     "1분 단위로 짜인 필수 최단 루틴만 딱딱 끝내고 정시 출발",
     "급해도 예쁜 건 포기 못 해! 삘 받는 립 하나 집어 들고 일단 뛰기"),
    ("외출할 때 내 파우치 속 상태는 어때?",
     "딱 필요한 쿠션, 립 1개, 인공눈물만 쏙 들어간 미니멀 파우치",
     "혹시 모르니까 립 3개, 수정용 패드, 퍼프, 거울까지 빵빵한 보부상 파우치"),
    ("화장품을 구입하기 전 후기를 찾아볼 때 나는?",
     "성분 안정성이나 내 피부 타입과의 맞춤 여부, 별점 낮은 후기부터 꼼꼼히 체크!",
     "인플루언서 발색샷이나 메이크업 유튜버의 추천 영상 위주로 확인!"),
    ("오랜만에 화장대를 대청소하기로 마음먹었다! 나의 정리 방식은?",
     "개봉일 확인하고 유통기한 지난 건 칼같이 버린 뒤 용도별로 각 맞춰 정리!",
     "예쁜 케이스는 한쪽에 모아 두고, 거의 안 쓰는 제품이라도 혹시 몰라 상자에 보관!"),
    ("친구가 내 화장대를 구경하면서 화장품 하나만 추천해 달라고 할 때 나는?",
     "친구 피부 타입부터 물어보고 가장 효과가 좋았던 실속템 하나를 추천!",
     "요새 내가 제일 빠져 있는 최애 브랜드의 신상이나 예쁜 아이템을 적극 추천!"),
    ("여행 가려고 파우치를 쌀 때 내 행동은?",
     "딱 일수와 스케줄에 맞춰서 필요한 샘플과 최소한의 제품만 챙김!",
     "거기 가서 어떤 옷 입을지 모르니까 이것저것 다 챙기다 보니 파우치가 여행 가방만 해짐!"),
]

# 결과: 이름, 한 줄 요약, 성향, 특징, 찰떡궁합(다른 결과의 이름표). 그림은 static/img/q_이름표.svg
BEAUTY_RESULTS = {
    "pingu": ("싹싹 긁어쓰는 알뜰 핑구", "버리기 전에 가위 가져와! 한 방울도 용납 못 해!",
              "성분도 깐깐하게 보고, 남은 화장품도 알뜰하게 싹싹 쓰는 실속파!",
              "과장 광고에 절대 안 속음. 화장대 위엔 오직 검증된 최애템만 생존해 있음.", "squirrel"),
    "rabbit": ("성분 분석가 돋보기 토끼", "피부 타입? 성분표 보고 내가 판단할게!",
               "화장품 사기 전에 성분 앱이랑 전문가 후기 다 털어 보는 꼼꼼이!",
               "파우치는 무겁지만 전부 이유가 있음. 친구 피부 고민도 다 해결해 주는 뷰티 박사.", "fox"),
    "cat": ("삘 받은 대로 칠하는 냥이", "오늘 기분엔 이 립이지! 딱 하나면 끝~",
            "복잡한 건 딱 질색! 그날 기분에 따라 손에 잡히는 포인트 제품 하나로 분위기 변신.",
            "화장 시간 10분 컷. 하지만 묘하게 오늘 스타일이랑 착붙이라 스타일리시함.", "bear"),
    "fox": ("예쁜 게 최고! 수집가 여우", "케이스가 귀엽다고? 그럼 일단 사야지!",
            "신상 패키지나 예쁜 한정판 나오면 눈 뒤집히는 감성 파탈!",
            "립스틱만 수십 개지만 하늘 아래 같은 핑크는 없다고 생각함. 화장대가 미술관임.", "rabbit"),
    "bear": ("착착 정리 칼각 곰돌이", "스킨-로션-선크림-쿠션, 순서 틀리면 불편해!",
             "루틴을 사랑하는 계획형! 화장대 위 제품들이 종류별로 각 맞춰 정렬되어 있음.",
             "바쁜 아침에도 당황하지 않고 3분 만에 화장 완료. 유통기한 지나면 바로 안녕.", "cat"),
    "squirrel": ("짤랑짤랑 보부상 다람쥐", "혹시 모르잖아? 쿨톤 립도 넣고 웜톤 립도 넣고!",
                 "파우치가 항상 터질 것 같은 내일의 대비왕!",
                 "친구가 \"아 립밤 두고 왔다\" 하면 가방에서 종류별로 3개 꺼내서 골라 쓰라고 함.", "pingu"),
    "magpie": ("반짝반짝 글리터 까치", "오늘의 주인공은 내 눈두덩이의 펄이다!",
               "영롱하고 반짝이는 건 일단 올리고 보는 화려함의 대명사!",
               "남들 시선 신경 안 쓰고 내가 좋아하는 스타일 도전하는 거 좋아함. 조명 받으면 무적!", "fennec"),
    "fennec": ("무심한 듯 힙한 사막여우", "노메이크업? 아니, 이건 '꾸안꾸'라는 거다.",
               "한 듯 안 한 듯 자연스러운 뷰티를 추구하는 미니멀리스트!",
               "톤업 크림에 립밤 하나 바르고 나왔는데 왠지 모르게 힙해 보임. 피부 관리에 더 집중함.", "magpie"),
}

# ── 패션: 옷장 속 내 패션 페르소나 찾기 ──
FASHION_QUESTIONS = [
    ("아침에 외출 준비를 할 때, 옷을 고르는 나의 기준은?",
     "오늘 날씨, 동선, 약속 장소의 분위기를 제일 먼저 고려한다.",
     "오늘 내 기분과 눈에 들어오는 마음에 드는 아이템을 먼저 집어 든다."),
    ("쇼핑몰에서 마음에 드는 옷을 발견했을 때 나의 행동은?",
     "원단 재질, 실측 사이즈 표, 소재 세탁법부터 꼼꼼하게 체크한다.",
     "착용 핏, 전체적인 디자인, 룩북의 분위기가 예쁘면 일단 담아 둔다."),
    ("길을 가다가 나와 똑같은 옷을 입은 사람을 마주쳤을 때 나는?",
     "별생각 없다. 흔한 디자인이거나 인기가 많은 제품인가 보다 하고 넘어간다.",
     "속으로 살짝 당황스럽고 민망해서 은근히 자리를 피하거나 걸음을 넓힌다."),
    ("중요한 모임이나 약속이 잡혔을 때 옷 준비는 어떻게 할까?",
     "전날 밤에 입을 옷, 신발, 가방까지 미리 조합해 두고 잠에 든다.",
     "당일 출발 직전에 거울 앞에 서서 이것저것 대보고 즉흥적으로 고른다."),
    ("나의 옷장을 열었을 때 전체적인 색감이나 스타일은 어떨까?",
     "무채색이나 베이지 계열 위주로, 서로 돌려 입기 편한 기본 아이템이 많다.",
     "패턴이 들어간 옷이나 포인트 컬러, 개성 있는 디테일의 옷들이 꽤 섞여 있다."),
    ("옷을 살 때 내가 더 중요하게 생각하는 것은?",
     "유행을 타지 않고 오래 입을 수 있는 클래식한 디자인과 내구성!",
     "요즘 트렌드에 맞고 남들과 다르게 돋보일 수 있는 감각적인 스타일!"),
    ("착용감과 착장 스타일 사이에서 고민될 때 나의 선택은?",
     "아무리 예뻐도 몸이 불편하고 거추장스러우면 결국 안 입게 된다.",
     "조금 답답하거나 불편해도 오늘 룩의 완성을 위해 참고 입는다."),
    ("친구가 \"오늘 옷 스타일 되게 색다르다!\"라고 했을 때 내 속마음은?",
     "이상하게 보이나? 내 체형에 안 맞나? 속으로 조금 신경 쓰인다.",
     "내 변신을 알아보았군! 기분 좋고 속으로 아주 만족스럽다."),
    ("계절이 바뀌어서 옷을 대대적으로 정리할 때 나의 스타일은?",
     "입는 옷과 안 입는 옷을 명확히 구분해서 오랫동안 안 입은 옷은 바로 정리한다.",
     "언젠가 다시 유행이 돌아오거나 조합해서 입을 수 있으니 우선 옷장에 둔다."),
    ("신발을 살 때 나의 기본적인 구매 패턴은?",
     "어디에나 편하게 맞춰 입을 수 있는 무난한 스니커즈나 단화!",
     "전체적인 코디에 포인트가 될 수 있는 독특한 디자인이나 컬러의 신발!"),
    ("액세서리(시계, 반지, 목걸이, 모자 등)를 활용하는 정도는?",
     "거추장스러운 걸 좋아하지 않아서 시계나 깔끔한 기본 아이템 1개 정도만 한다.",
     "그날의 룩을 완성하기 위해 여러 포인트 아이템을 적절히 레이어드해서 착용한다."),
    ("내가 생각하는 최고의 패션이란?",
     "내 몸에 딱 맞고 단정하며, 언제 어디서나 깔끔한 인상을 주는 옷!",
     "나만의 개성을 자유롭게 표현하고, 나를 가장 빛나게 만들어 주는 옷!"),
]

# 결과: 이름, 한 줄 요약, 특징, 추천 스타일
FASHION_RESULTS = {
    "minimal": ("엠버서더형 미니멀리스트", "군더더기 없는 깔끔함의 정석, 핏과 재질로 승부한다!",
                "군더더기 없는 디자인과 고급스러운 소재, 정갈한 핏을 선호합니다. 유행에 휘둘리지 않고 나만의 명확한 기준을 가지고 있으며, "
                "어디서나 단정하고 세련된 인상을 줍니다.",
                "셔츠, 슬랙스, 원톤 코디, 깔끔한 로퍼나 단화"),
    "casual": ("착붙핏 실용주의자", "편안함과 스타일 두 마리 토끼를 다 잡는 밸런스 능력자!",
               "활동성과 편안함을 최우선으로 두면서도 무심한 듯 힙한 느낌을 잘 살립니다. 과한 꾸밈보다는 톤온톤 매치나 가벼운 모자, "
               "신발 포인트로 은근한 센스를 발휘합니다.",
               "원마일 웨어, 캐주얼 데님, 오버핏 맨투맨, 스포티 룩"),
    "trend": ("감각적인 트렌드 세터", "트렌드의 중심에서 남들보다 한발 앞서가는 분위기 장인!",
              "요즘 유행하는 핏, 컬러, 브랜드에 민감하며 이를 자신만의 방식으로 감각 있게 조합합니다. 지나치게 과하지 않으면서도 "
              "트렌디한 포인트를 살려 사람들의 시선을 끄는 스타일입니다.",
              "블록코어, 스트릿 캐주얼, 레이어드 룩, 컬러 포인트 액세서리"),
    "scene": ("독보적 씬스틸러", "세상이 나의 런웨이! 과감한 도전으로 개성을 표현하는 아티스트!",
              "남들과 똑같은 옷은 거부합니다. 독특한 실루엣, 과감한 패브릭, 화려한 액세서리를 활용해 자신만의 독창적인 세계관을 "
              "의상으로 완성하는 패션의 개척자입니다.",
              "빈티지 믹스매치, 히피 룩, 아방가르드 스타일, 강렬한 고글/헤드폰 레이어드"),
}

# 주소에 쓰는 이름 → (제목, 꼬리표, 질문들, 결과들, 고르는 화면에 세울 그림 셋)
TESTS = {
    "beauty": ("내 화장대 속 숨은 캐릭 찾기!", "Beauty BTI", BEAUTY_QUESTIONS, BEAUTY_RESULTS, ("q_rabbit", "q_pingu", "q_cat")),
    "fashion": ("옷장 속 내 패션 페르소나 찾기", "Fashion BTI", FASHION_QUESTIONS, FASHION_RESULTS, ("q_minimal", "q_scene", "q_trend")),
}

# 뷰티 질문은 두 가지를 잰다. A 는 실속·심플 쪽, B 는 감성·맥시멀 쪽 (번호는 0부터)
REAL = (0, 1, 2, 6, 8)       # 실속 ↔ 감성: Q1 세일, Q2 틴트, Q3 튜브, Q7 후기, Q9 추천
SIMPLE = (3, 4, 5, 7, 9)     # 심플 ↔ 맥시멀: Q4 칭찬, Q5 15분, Q6 파우치, Q8 정리, Q10 여행


def beauty_result(answers):
    """두 축에서 각각 어느 쪽인지 보고(다섯 중 셋 이상), 그 둘 중 더 뚜렷한 쪽의 캐릭터를 고른다.
    비기면 실속·감성 축의 캐릭터로 한다."""
    real = sum(answers[i] == "A" for i in REAL)          # 실속 (0~5)
    simple = sum(answers[i] == "A" for i in SIMPLE)      # 심플 (0~5)
    feel, much = 5 - real, 5 - simple                    # 감성, 맥시멀
    if real >= 3 and simple >= 3:
        return "pingu" if real >= simple else "bear"
    if real >= 3:
        return "rabbit" if real >= much else "squirrel"
    if simple >= 3:
        return "cat" if feel >= simple else "fennec"
    return "fox" if feel >= much else "magpie"


def fashion_result(answers):
    """A 를 고른 수로 정한다. 9개 이상 / 6~8개 / 4~5개(B 가 7~8개) / 3개 이하(B 가 9개 이상).
    6대 6 은 A 쪽(실용주의자)으로 친다."""
    a = answers.count("A")
    if a >= 9:
        return "minimal"
    if a >= 6:
        return "casual"
    if a >= 4:
        return "trend"
    return "scene"


def valid(key, answers):
    """답이 그 테스트의 질문 수만큼 있고 A, B 로만 되어 있나"""
    return key in TESTS and len(answers) == len(TESTS[key][2]) and set(answers) <= {"A", "B"}


def result(key, answers):
    if key == "beauty":
        return beauty_result(answers)
    return fashion_result(answers)


def tickets(gift, made, used):
    """쓸 수 있는 테스트 티켓 수. 처음 받은 것 + 정원에서 바꾼 것 - 쓴 것"""
    return max(0, gift + made - used)


def _connect():
    conn = storage.connect()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS quiz_state(
        user_id INTEGER PRIMARY KEY,
        gift INTEGER NOT NULL DEFAULT 0,
        used INTEGER NOT NULL DEFAULT 0
    )""")
    conn.execute("""
    CREATE TABLE IF NOT EXISTS quiz_results(
        user_id INTEGER NOT NULL,
        quiz TEXT NOT NULL,
        result TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(user_id, quiz)
    )""")
    return conn


def enter(user_id):
    """심리테스트에 처음 들어온 사람에게 티켓 한 장을 준다. 방금 줬으면 True."""
    conn = _connect()
    first = conn.execute("SELECT 1 FROM quiz_state WHERE user_id=?", (user_id,)).fetchone() is None
    if first:
        conn.execute("INSERT INTO quiz_state (user_id, gift, used) VALUES (?, 1, 0)", (user_id,))
        conn.commit()
    conn.close()
    return first


def ticket_count(user_id):
    conn = _connect()
    row = conn.execute("SELECT gift, used FROM quiz_state WHERE user_id=?", (user_id,)).fetchone()
    conn.close()
    gift, used = (row["gift"], row["used"]) if row is not None else (0, 0)
    return tickets(gift, garden.tickets_made(user_id), used)


def finish(user_id, key, answers, now=None):
    """테스트를 끝낸다. 티켓 한 장을 쓰고 결과를 저장한 뒤 결과 이름표를 돌려준다. 답이 이상하거나 티켓이 없으면 None."""
    now = now or datetime.now()
    if not valid(key, answers) or ticket_count(user_id) < 1:
        return None
    name = result(key, answers)
    conn = _connect()
    conn.execute("INSERT OR IGNORE INTO quiz_state (user_id, gift, used) VALUES (?, 0, 0)", (user_id,))
    conn.execute("UPDATE quiz_state SET used = used + 1 WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM quiz_results WHERE user_id=? AND quiz=?", (user_id, key))
    conn.execute("INSERT INTO quiz_results (user_id, quiz, result, created_at) VALUES (?,?,?,?)",
                 (user_id, key, name, now.strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    return name


def last_result(user_id, key):
    """그 테스트에서 마지막으로 나온 결과 이름표. 한 적이 없으면 None"""
    conn = _connect()
    row = conn.execute("SELECT result FROM quiz_results WHERE user_id=? AND quiz=?", (user_id, key)).fetchone()
    conn.close()
    if row is None or row["result"] not in TESTS[key][3]:
        return None
    return row["result"]

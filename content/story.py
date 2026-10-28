"""
나화 이야기 (만화)
컷 하나 = (설명 한 줄, 그림). 설명은 컷 맨 위에 적고, 대사는 캐릭터 머리 위 말풍선에 넣는다.
그림은 static/img 의 그림을 나란히 세워서 만든다. 폰 너비(컷 안쪽 260px)에 맞춰 크기를 정했다.
"""
from datetime import date


def img(name, width, cls=""):
    return f'<img class="{cls}" src="/static/img/{name}.svg" width="{width}" alt="">'


def actor(name, width, say="", mark="", cls=""):
    """캐릭터 한 명. say 는 머리 위 말풍선, mark 는 말풍선 없이 머리 위에 띄우는 글자(두근! 같은 것)"""
    top = ""
    if say:
        top = f'<span class="t-say">{say}</span>'
    elif mark:
        top = f'<span class="t-mark">{mark}</span>'
    return f'<div class="t-act {cls}">{top}{img(name, width)}</div>'


def stage(*parts, road=False):
    """발 높이를 맞춰 나란히 세운다. road 면 발밑에 길을 그린다."""
    cls = "t-stage road" if road else "t-stage"
    return f'<div class="{cls}">{"".join(parts)}</div>'


def col(*parts):
    """위아래로 쌓는다"""
    return f'<div class="t-col">{"".join(parts)}</div>'


def mark(text):
    return f'<span class="t-mark">{text}</span>'


def slip(text):
    """포춘쿠키 쪽지"""
    return f'<div class="t-slip">{text}</div>'


def shot(inner, cls=""):
    """카메라에 찍힌 사진 한 장"""
    return f'<div class="t-shot {cls}"><s class="a"></s><s class="b"></s><s class="c"></s><s class="d"></s>{inner}</div>'


def screen(title, inner):
    """나화 앱 화면"""
    return f'<div class="t-scr"><h4>{title}</h4>{inner}</div>'


def field(label, value, cls=""):
    """'맞게 읽었나요?' 화면의 칸 하나. miss: 못 읽은 칸(점선), on: 누른 칸"""
    return f'<div class="t-fld {cls}"><b>{label}</b>{value}</div>'


def box_date():
    """오늘부터 2년 뒤. 처음 만화의 상자 날짜로 쓴다"""
    today = date.today()
    return f"{today.year + 2}.{today.month:02d}.{today.day:02d}"


def product(pao, cls=""):
    """크림 상자. 아래쪽에 상자 날짜와 통 그림이 같이 있다. cls="big" 이면 크게"""
    return (f'<div class="prod {cls}"><div class="pname">수분 크림</div>'
            f'<div class="marks"><span class="exp">{box_date()}<br>까지</span>{img(pao, 34)}</div></div>')


HEART = "<i>♥</i>"

# ── 첫 만남 ──
MEET = [
    ("나화몬이 꽃 구경에 빠져 있네요?",
     stage(img("g_daisy", 38), img("g_tulip", 38), actor("nahwamon_happy", 128), img("g_rose", 38), road=True)),
    ("지나가려는 브라운 동그리…",
     stage(actor("nawamon", 90), mark("…"), actor("nahwamon_happy", 98), img("g_tulip", 34), road=True)),
    ("나화몬이 자꾸 길을 막으니까 한소리 하네요.",
     stage(actor("nawamon_sweat", 88, say="나와."),
           img("nahwamon_happy", 58, "t-ghost l"), img("nahwamon_happy", 98), img("nahwamon_happy", 58, "t-ghost r"), road=True)),
    ("나화몬이 목소리가 들리는 곳을 봐요.<br>어머! 나화몬이 첫눈에 반했나 봐요.",
     stage(actor("nahwamon_love", 146, mark=f"두근! {HEART}"), actor("nawamon", 92), road=True)),
    ("길은 안 비켜 주고 이름부터 물어요.",
     stage(actor("nahwamon_love", 124, say="이름이 뭐야?"), actor("nawamon_sweat", 110, say="나와;;"), road=True)),
    ("이름인 줄 알았나 봐요.",
     stage(actor("nahwamon_happy", 124, say="아~ '나와'구나! 나와몬!"), actor("nawamon_sweat", 110, say="…그게 아니라."), road=True)),
    ("나와몬이 된 동그리…<br>나화몬의 짝사랑 이루어질 수 있을까요?",
     stage(actor("nawamon", 90), mark(f"{HEART}{HEART}"), actor("nahwamon_love", 116, say="나와몬~!"), road=True)),
]

# ── 포춘쿠키 대소동 ──
COOKIE = [
    ("나화몬이 오늘의 포춘쿠키를 꺼냈어요.",
     col(stage(actor("nahwamon_happy", 118), img("fc_jar", 84)), slip("오늘 좋아하는 친구와<br>마주칩니다."))),
    ("어? 마침 나와몬이 지나가네요.",
     stage(actor("nahwamon", 112, mark="!"), mark("…"), actor("nawamon", 94), road=True)),
    ("쪽지가 맞았다며 쫓아가는 나화몬.",
     stage(actor("nawamon_sweat", 90), mark("≡"), actor("nahwamon_love", 114, say=f"나와몬~! {HEART}"), road=True)),
    ("겨우 숨은 나와몬도 쿠키를 열어 봤어요.",
     col(actor("nawamon_sweat", 126), slip("오늘은 도망쳐도<br>소용없습니다."))),
]

# ── 사진 대작전 ──
SPROUT_ONLY = shot(img("nawamon", 190, "t-low"))
PHOTO = [
    ("나화몬이 짝남 나와몬의 사진을 찍으려고 해요!",
     stage(actor("nahwamon_happy", 112, say="같이 찍자!"), img("ic_cam", 48), actor("nawamon", 84), road=True)),
    ("찰칵! 어라, 나와몬이 피했어요.",
     shot(img("nawamon", 96, "t-right") + mark("휙"))),
    ("한 번 더! 이번에도 휙.",
     shot(img("nawamon", 96, "t-left") + mark("휙"), "flip")),
    ("세 번째. 새싹 끝만 겨우 찍혔네요.",
     SPROUT_ONLY),
    ("그 사진을 나화의 '사진으로 등록'에 넣어 봐요.",
     screen("사진으로 등록", shot(img("nawamon", 150, "t-low"), "small") + '<div class="t-wait">읽고 있어요…</div>')),
    ("나화는 나와몬을 못 읽었대요.",
     stage(screen("맞게 읽었나요?", field("브랜드", "못 읽었어요", "miss") + field("제품명", "새싹?") + field("사용기간", "못 읽었어요", "miss")),
           actor("nahwamon_happy", 74, say="푸핫!"))),
    ("나화몬이 직접 입력하려나 본데요?",
     stage(actor("nahwamon_hi", 88, say="눌러서<br>고쳐야지!", cls="t-tap"),
           screen("맞게 읽었나요?", field("브랜드", "못 읽었어요", "miss") + field("제품명", "새싹?") + field("사용기간", "못 읽었어요", "miss on")))),
    ("나와몬과 평생 함께하고 싶은 마음을 적었네요.<br>나와몬도 은근 좋아하는 듯…?",
     stage(screen("맞게 읽었나요?", field("제품명", "나와몬") + field("사용기간", f"평생 {HEART}")), actor("nawamon_blush", 80))),
]

# 주소에 쓰는 이름 → (제목, 컷들). 적힌 순서가 다음 화 순서다
STORIES = {
    "meet": ("첫 만남", MEET),
    "cookie": ("포춘쿠키 대소동", COOKIE),
    "photo": ("사진 대작전", PHOTO),
}


def next_key(key):
    """다음 화의 이름. 마지막 화면 None"""
    keys = list(STORIES)
    i = keys.index(key) + 1
    if i < len(keys):
        return keys[i]
    return None


def episodes():
    """고르는 화면에 보여 줄 (주소, 제목, 표지 그림). 1화는 가입할 때 보는 처음 만화다"""
    return [
        ("/welcome", "날짜가 두 개", product("pao_12") + img("pao_12", 74)),
        ("/story/meet", "첫 만남", actor("nahwamon_love", 92) + actor("nawamon_sweat", 74, say="나와;;")),
        ("/story/cookie", "포춘쿠키 대소동", img("fc_jar", 64) + actor("nahwamon_happy", 96)),
        ("/story/photo", "사진 대작전", actor("nahwamon_happy", 78, say="찰칵!") + img("ic_cam", 38) + img("nawamon", 82)),
    ]

from cosmetics import date_utils

# 예시 화장품: (브랜드, 제품명, 종류, 사용기간(개월), 개봉한 지 며칠)
SAMPLE = [
    ("롬앤", "벨벳 틴트", "립", 6, 185),
    ("라운드랩", "독도 토너", "토너·스킨", 6, 180),
    ("라운드랩", "수분 크림", "크림·로션", 6, 170),
    ("클리오", "킬 커버 쿠션", "쿠션", 12, 243),
]

def sample_items(today):
    items = []
    for brand, name, kind, pao, ago in SAMPLE:
        item = {}
        item["brand"] = brand
        item["name"] = name
        item["category"] = kind
        item["pao_month"] = pao
        item["open_date"] = str(date_utils.day_ago(ago, today))
        items.append(item)
    return items

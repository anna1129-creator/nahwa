CATEGORIES = {
    "기초" : ["토너·스킨","세럼·앰플","크림·로션","선크림","클렌저","마스크팩"],
    "피부" : ["파운데이션·컨실러·비비","파우더","쿠션","프라이머·메이크업베이스"],
    "색조" : ["립","마스카라·아이라이너","섀도우","블러셔"],
    "기타" : ["기타"]
}

PAO_GUESS = {
    "마스카라·아이라이너":3,
    "토너·스킨" :6,
    "크림·로션" :6,
    "세럼·앰플" :6,
    "선크림" : 6,
    "클렌저" : 12,
    "마스크팩" : 6,
    "파운데이션·컨실러·비비" :6,
    "파우더" : 12,
    "쿠션" : 6,
    "프라이머·메이크업베이스" : 6,
    "립" : 6,
    "섀도우" :12,
    "블러셔" : 12,
    "기타":3
}

def guess_pao(small):
    return PAO_GUESS.get(small)


FRIEND = {"기초": "f_drop", "피부": "f_puff", "색조": "f_lip"}

def big_of(small):
    for big, smalls in CATEGORIES.items():
        if small in smalls:
            return big
    return None

def friend(small):
    if small in ("크림·로션", "선크림"):
        return "f_cream"
    return FRIEND.get(big_of(small), "nahwamon")

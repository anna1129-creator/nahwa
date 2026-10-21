import vision

def test_빈칸채우기():
    old = {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": None}
    new = {"brand": None, "name": None, "pao_month": 12}
    result = vision.merge_read(old,new)
    assert result == {"brand": "밀크터치", "name": "콜라겐 크림", "pao_month": 12}

def test_빈칸돌려주기():
    read = {"brand": "밀크터치", "name": "크림", "pao_month": 12}
    result = vision.missing_fields(read)
    assert result == []

def test_사용기간_숫자():
    result = vision.clean_result('{"brand": "밀크터치", "name": "크림", "pao_month": 12}')
    assert result["pao_month"] == 12

def test_사용기간_글자로_와도_숫자로():
    for sent in ['"12"', '"12M"', '"12 M"', '"12개월"', '12.0']:
        result = vision.clean_result('{"brand": null, "name": null, "pao_month": ' + sent + '}')
        assert result["pao_month"] == 12

def test_사용기간이_아닌_값은_버림():
    for sent in ['"2027.05"', '"12M 이후"', 'true', '0', '120', '"없음"', 'null']:
        result = vision.clean_result('{"brand": null, "name": null, "pao_month": ' + sent + '}')
        assert result["pao_month"] is None

def test_JSON이_아니면_모두_빈칸():
    assert vision.clean_result('{"brand": "토너", "name": "수분') == {"brand": None, "name": None, "pao_month": None}
    assert vision.clean_result('[12]') == {"brand": None, "name": None, "pao_month": None}
